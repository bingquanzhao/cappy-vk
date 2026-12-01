"""Independently compute operating metrics from the source Parquet and reconcile Doris."""

import argparse
import hashlib
import json
import tempfile
import time
from pathlib import Path

import duckdb

from build import WEEKS
from run_history import ROOT, record_run
from settings import connection

MEASURES = (
    "exposures",
    "positive_watches",
    "watch_seconds",
    "watches_10s",
    "observed_completions",
    "measurable_completions",
    "likes",
    "dislikes",
    "shares",
    "bookmarks",
    "author_clicks",
    "comment_opens",
)


REFERENCE_COHORT_SQL = """WITH users AS (
    SELECT user_id,
           MAX(CASE WHEN week_no = 0 THEN 1 ELSE 0 END) AS reached_w0,
           SUM(CASE WHEN week_no IN (0, 1) THEN bookmarks ELSE 0 END) AS prior_bookmarks,
           SUM(CASE WHEN week_no = 1 THEN standard_views ELSE 0 END) AS standard_views,
           SUM(CASE WHEN week_no = 1 THEN expanded_views ELSE 0 END) AS expanded_views,
           SUM(CASE WHEN week_no = 2 THEN bookmarks ELSE 0 END) AS future_bookmarks
    FROM source_week GROUP BY user_id
)
SELECT user_id, standard_views, expanded_views, future_bookmarks
FROM users
WHERE reached_w0 = 1 AND prior_bookmarks = 0 AND expanded_views >= 3
"""

COHORT_SQL = """WITH qualifying_users AS (
    SELECT user_id FROM dwd_vk_video_exposure
    WHERE week_no = 1 AND (watch_seconds >= 10 OR (duration_seconds BETWEEN 1 AND 9 AND observed_complete))
    GROUP BY user_id HAVING COUNT(*) >= 3
), temporary_rule AS (
    SELECT BITMAP_UNION(TO_BITMAP(user_id)) AS members FROM qualifying_users
), eligibility AS (
    SELECT BITMAP_ANDNOT(
               BITMAP_UNION(IF(week_no = 0 AND tag_code = 'reached', members, BITMAP_EMPTY())),
               BITMAP_UNION(IF(week_no IN (0, 1) AND tag_code = 'bookmarked', members, BITMAP_EMPTY()))
           ) AS eligible,
           BITMAP_UNION(IF(week_no = 1 AND tag_code = 'deep_viewer', members, BITMAP_EMPTY())) AS standard,
           BITMAP_UNION(IF(week_no = 2 AND tag_code = 'bookmarked', members, BITMAP_EMPTY())) AS outcome
    FROM ads_vk_user_tag_week WHERE rule_version = 1
), cohorts AS (
    SELECT BITMAP_AND(e.eligible, e.standard) AS standard,
           BITMAP_AND(e.eligible, t.members) AS expanded,
           BITMAP_AND(e.eligible, BITMAP_ANDNOT(t.members, e.standard)) AS added, e.outcome
    FROM eligibility e CROSS JOIN temporary_rule t
), counts AS (
    SELECT BITMAP_COUNT(standard) AS standard_users, BITMAP_AND_COUNT(standard, outcome) AS standard_converted,
           BITMAP_COUNT(expanded) AS expanded_users, BITMAP_AND_COUNT(expanded, outcome) AS expanded_converted,
           BITMAP_COUNT(added) AS added_users, BITMAP_AND_COUNT(added, outcome) AS added_converted
    FROM cohorts
)
SELECT counts.*,
       ROUND(100.0 * standard_converted / NULLIF(standard_users, 0), 4) AS standard_bookmark_pct,
       ROUND(100.0 * expanded_converted / NULLIF(expanded_users, 0), 4) AS expanded_bookmark_pct,
       ROUND(100.0 * added_converted / NULLIF(added_users, 0), 4) AS added_bookmark_pct
FROM counts
"""

OVERLAP_SQL = """WITH audiences AS (
    SELECT BITMAP_UNION(IF(tag_code = 'deep_viewer', members, BITMAP_EMPTY())) AS deep,
           BITMAP_UNION(IF(tag_code = 'bookmarked', members, BITMAP_EMPTY())) AS saved
    FROM ads_vk_user_tag_week WHERE week_no = 1 AND rule_version = 1
)
SELECT BITMAP_COUNT(deep) AS deep_users, BITMAP_COUNT(saved) AS bookmark_users,
       BITMAP_AND_COUNT(deep, saved) AS both_users,
       BITMAP_COUNT(BITMAP_ANDNOT(deep, saved)) AS deep_only,
       BITMAP_COUNT(BITMAP_ANDNOT(saved, deep)) AS bookmark_only FROM audiences
"""

RETENTION_SQL = """WITH audience AS (
    SELECT BITMAP_UNION(IF(week_no = 0, members, BITMAP_EMPTY())) AS base,
           BITMAP_UNION(IF(week_no = 1, members, BITMAP_EMPTY())) AS w1,
           BITMAP_UNION(IF(week_no = 2, members, BITMAP_EMPTY())) AS w2
    FROM ads_vk_user_tag_week WHERE tag_code = 'reached' AND rule_version = 1
)
SELECT BITMAP_COUNT(base) AS reached_w0,
       BITMAP_AND_COUNT(base, w1) AS returned_w1,
       BITMAP_AND_COUNT(base, w2) AS returned_w2,
       BITMAP_AND_COUNT(BITMAP_AND(base, w1), w2) AS present_all_weeks
FROM audience
"""

ORDERED_FUNNEL_SQL = """WITH per_user AS (
    SELECT user_id,
           MIN(IF(watch_seconds >= 10, source_row_no, NULL)) AS first_watch,
           MAX(IF(bookmarked, source_row_no, NULL)) AS last_bookmark
    FROM dwd_vk_video_exposure WHERE week_no = 1 GROUP BY user_id
)
SELECT COUNT(*) AS reached,
       COUNT(first_watch) AS watched_at_least_10s,
       SUM(IF(last_bookmark > first_watch, 1, 0)) AS bookmarked_on_later_exposure
FROM per_user
"""

CONTENT_PERFORMANCE_SQL = """WITH classified AS (
    SELECT CASE WHEN v.duration_seconds BETWEEN 1 AND 9 THEN '01-09'
                WHEN v.duration_seconds BETWEEN 10 AND 29 THEN '10-29'
                WHEN v.duration_seconds BETWEEN 30 AND 59 THEN '30-59'
                WHEN v.duration_seconds BETWEEN 60 AND 254 THEN '60-254'
                ELSE 'outside_measurement' END AS duration_band,
           w.exposures, w.observed_completions, w.measurable_completions, w.bookmarks
    FROM dws_vk_video_week w JOIN dim_vk_video v ON w.item_id = v.item_id
    WHERE w.week_no = 1
)
SELECT duration_band, SUM(exposures) AS exposures, SUM(observed_completions) AS completions,
       SUM(measurable_completions) AS measurable, SUM(bookmarks) AS bookmarks,
       ROUND(100.0 * SUM(observed_completions) / NULLIF(SUM(measurable_completions), 0), 4) AS completion_pct,
       ROUND(100.0 * SUM(bookmarks) / NULLIF(SUM(exposures), 0), 4) AS bookmark_pct
FROM classified GROUP BY duration_band ORDER BY duration_band
"""


def reference(source, inputs=ROOT):
    manifest = json.loads((inputs / "source.json").read_text())
    for name, entry in manifest["files"].items():
        with (source / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != entry["sha256"]:
                raise ValueError(f"SHA-256 mismatch: {name}")
    with duckdb.connect() as local:
        local.execute("SET threads=6")
        local.execute("SET memory_limit='10GB'")
        local.execute(
            "CREATE TEMP TABLE item AS SELECT item_id, duration FROM read_parquet(?)",
            [str(source / "items_metadata.parquet")],
        )
        weekly = []
        for week in range(3):
            path = str(source / f"week_{week:02d}.parquet")
            # Source row number is zero-based in DuckDB. Doris reserves 1 for the first exposure.
            local.execute(
                "CREATE OR REPLACE TEMP TABLE events AS SELECT e.*, i.duration FROM "
                "read_parquet(?, file_row_number=true) e LEFT JOIN item i USING (item_id)",
                [path],
            )
            row = local.execute("""
                SELECT COUNT(*), COUNT(*) FILTER (WHERE timespent > 0), SUM(timespent),
                       COUNT(*) FILTER (WHERE timespent >= 10),
                       COUNT(*) FILTER (WHERE duration BETWEEN 1 AND 254 AND timespent >= duration),
                       COUNT(*) FILTER (WHERE duration BETWEEN 1 AND 254),
                       SUM("like"::INT), SUM(dislike::INT), SUM(share::INT), SUM(bookmark::INT),
                       SUM(click_on_author::INT), SUM(open_comments::INT) FROM events""").fetchone()
            weekly.append(row)
            insert = (
                "CREATE TEMP TABLE source_week AS "
                if week == 0
                else "INSERT INTO source_week "
            )
            local.execute(
                insert
                + """SELECT ?::INT AS week_no, user_id, COUNT(*) AS exposures,
                          COUNT(*) FILTER (WHERE timespent >= 10) AS standard_views,
                          COUNT(*) FILTER (WHERE timespent >= 10 OR
                              (duration BETWEEN 1 AND 9 AND timespent >= duration)) AS expanded_views,
                          COUNT(*) FILTER (WHERE bookmark) AS bookmarks,
                          BOOL_OR(click_on_author) AS visited_author, BOOL_OR(share) AS shared, BOOL_OR(dislike) AS disliked,
                          MIN(file_row_number) FILTER (WHERE timespent >= 10) AS first_watch,
                          MAX(file_row_number) FILTER (WHERE bookmark) AS last_bookmark
                          FROM events GROUP BY user_id""",
                [week],
            )
            if week == 1:
                bands = local.execute("""SELECT CASE WHEN duration BETWEEN 1 AND 9 THEN '01-09'
                            WHEN duration BETWEEN 10 AND 29 THEN '10-29' WHEN duration BETWEEN 30 AND 59 THEN '30-59'
                            WHEN duration BETWEEN 60 AND 254 THEN '60-254' ELSE 'outside_measurement' END AS band,
                            COUNT(*), COUNT(*) FILTER (WHERE duration BETWEEN 1 AND 254 AND timespent >= duration),
                            COUNT(*) FILTER (WHERE duration BETWEEN 1 AND 254), COUNT(*) FILTER (WHERE bookmark)
                            FROM events GROUP BY band ORDER BY band""").fetchall()
                sentinels = local.execute("""SELECT file_row_number+1, user_id, item_id, place, platform, agent,
                            timespent, "like", dislike, share, bookmark, click_on_author, open_comments
                            FROM events WHERE file_row_number IN (0, 524287, 524288, 1048575, 104792374)
                            ORDER BY file_row_number""").fetchall()
            print(f"Parquet week {week}: reconciler scanned {row[0]} rows", flush=True)
        local.execute("CREATE TEMP TABLE cohort AS " + REFERENCE_COHORT_SQL)
        cohort = local.execute("""SELECT count(*) FILTER (WHERE standard_views >= 3),
                            count(*) FILTER (WHERE standard_views >= 3 AND future_bookmarks > 0),
                            count(*), count(*) FILTER (WHERE future_bookmarks > 0),
                            count(*) FILTER (WHERE standard_views < 3),
                            count(*) FILTER (WHERE standard_views < 3 AND future_bookmarks > 0) FROM cohort""").fetchone()
        example = local.execute("""SELECT user_id, standard_views, expanded_views, future_bookmarks FROM cohort
                 WHERE standard_views < 3 AND future_bookmarks > 0 ORDER BY user_id LIMIT 1""").fetchone()
        overlap = local.execute("""SELECT count(*) FILTER (WHERE standard_views >= 3),
                  count(*) FILTER (WHERE bookmarks > 0), count(*) FILTER (WHERE standard_views >= 3 AND bookmarks > 0),
                  count(*) FILTER (WHERE standard_views >= 3 AND bookmarks = 0),
                  count(*) FILTER (WHERE standard_views < 3 AND bookmarks > 0) FROM source_week WHERE week_no=1""").fetchone()
        retention = local.execute("""WITH masks AS (SELECT user_id, bit_or(1 << week_no) AS m
                  FROM source_week GROUP BY user_id) SELECT COUNT(*), COUNT(*) FILTER (WHERE m&1=1),
                  COUNT(*) FILTER (WHERE m&3=3), COUNT(*) FILTER (WHERE m&5=5),
                  COUNT(*) FILTER (WHERE m=7) FROM masks""").fetchone()
        funnel = local.execute("""SELECT COUNT(*), COUNT(first_watch), COUNT(*) FILTER (WHERE last_bookmark>first_watch)
                            FROM source_week WHERE week_no=1""").fetchone()
        users_per_week = local.execute(
            "SELECT COUNT(*) FROM source_week GROUP BY week_no ORDER BY week_no"
        ).fetchall()
        tags = local.execute("""SELECT week_no, COUNT(*) FILTER (WHERE visited_author),
                              COUNT(*) FILTER (WHERE bookmarks>0), COUNT(*) FILTER (WHERE standard_views>=3),
                              COUNT(*) FILTER (WHERE disliked), COUNT(*), COUNT(*) FILTER (WHERE shared)
                              FROM source_week GROUP BY week_no ORDER BY week_no""").fetchall()
        return json.loads(
            json.dumps(
                dict(
                    weekly=weekly,
                    tags=tags,
                    bands=bands,
                    sentinels=sentinels,
                    cohort=cohort,
                    example=example,
                    overlap=overlap,
                    retention=retention,
                    funnel=funnel,
                    users_per_week=users_per_week,
                )
            )
        )


def equality(actual, expected, metric):
    if actual != expected:
        raise ValueError(f"{metric}: Doris={actual}, source={expected}")


def doris(ref, inputs=ROOT):
    results = {}
    with connection() as db, db.cursor() as q:
        q.execute("SET query_timeout=1200")
        for name, key, sql in (
            ("cohort", "cohort", COHORT_SQL),
            ("overlap", "overlap", OVERLAP_SQL),
            ("retention", "retention", RETENTION_SQL),
            ("ordered_funnel", "funnel", ORDERED_FUNNEL_SQL),
        ):
            start = time.perf_counter()
            q.execute(sql)
            observed = q.fetchone()
            expected = ref[key][1:] if name == "retention" else ref[key]
            row = list(map(int, observed[: len(expected)]))
            equality(row, expected, name)
            if name == "cohort":
                for pos in (0, 2, 4):
                    ratio = float(observed[6 + pos // 2])
                    equality(
                        round(100 * expected[pos + 1] / expected[pos], 4),
                        ratio,
                        "cohort rate",
                    )
                    row.append(ratio)
            results[name] = dict(zip((c[0] for c in q.description), row))
            print(f"Doris {name}: {time.perf_counter() - start:.2f}s", flush=True)
        q.execute(CONTENT_PERFORMANCE_SQL)
        bands = [
            [
                r[0],
                *map(int, r[1:5]),
                *(float(v) if v is not None else None for v in r[5:]),
            ]
            for r in q.fetchall()
        ]
        equality([b[:5] for b in bands], ref["bands"], "content performance")
        for (
            band,
            exposures,
            completed,
            measurable,
            bookmarks,
            completion_pct,
            bookmark_pct,
        ) in bands:
            equality(
                completion_pct,
                round(100 * completed / measurable, 4) if measurable else None,
                band,
            )
            equality(
                bookmark_pct,
                round(100 * bookmarks / exposures, 4) if exposures else None,
                band,
            )
        results["content_performance_w1"] = [
            dict(zip((c[0] for c in q.description), r)) for r in bands
        ]
        q.execute(
            "SELECT BITMAP_UNION_COUNT(members) FROM ads_vk_user_tag_week WHERE tag_code='reached' AND rule_version=1"
        )
        results["observed_users_3w"] = q.fetchone()[0]
        equality(
            results["observed_users_3w"],
            ref["retention"][0],
            "three-week distinct users",
        )
        q.execute("""SELECT week_no, tag_code, BITMAP_COUNT(members) FROM ads_vk_user_tag_week
                      WHERE rule_version=1 ORDER BY week_no, tag_code""")
        tags = (
            "author_visitor",
            "bookmarked",
            "deep_viewer",
            "negative_feedback",
            "reached",
            "shared",
        )
        expected_tags = [
            [w, tag, count]
            for w, *counts in ref["tags"]
            for tag, count in zip(tags, counts)
        ]
        equality(
            [list(r) for r in q.fetchall()],
            expected_tags,
            "all version-1 tag populations",
        )
        weekly = ref["weekly"]
        for table in ("dws_vk_user_week", "dws_vk_video_week"):
            aggregates = ", ".join(f"SUM({m})" for m in MEASURES)
            q.execute(
                f"SELECT {aggregates} FROM {table} GROUP BY week_no ORDER BY week_no"
            )
            equality([list(map(int, r)) for r in q.fetchall()], weekly, table)
        q.execute(
            "SELECT COUNT(*) FROM dws_vk_user_week GROUP BY week_no ORDER BY week_no"
        )
        equality(
            [list(r) for r in q.fetchall()], ref["users_per_week"], "weekly user grain"
        )
        q.execute(
            "SELECT COUNT(*) FROM dws_vk_video_week GROUP BY week_no ORDER BY week_no"
        )
        videos = [r[0] for r in q.fetchall()]
        results["weeks"] = [
            dict(
                week_no=w,
                users=ref["users_per_week"][w][0],
                videos=videos[w],
                **dict(zip(MEASURES, row)),
            )
            for w, row in enumerate(weekly)
        ]
        for table in ("ods_vk_interactions", "dwd_vk_video_exposure"):
            q.execute(f"SELECT COUNT(*) FROM {table} GROUP BY week_no ORDER BY week_no")
            equality([r[0] for r in q.fetchall()], list(WEEKS), table)
        q.execute("""SELECT source_row_no,user_id,item_id,place_code,platform_code,agent_code,watch_seconds,
                         liked,disliked,shared,bookmarked,clicked_author,opened_comments FROM dwd_vk_video_exposure
                         WHERE week_no=1 AND source_row_no IN (1,524288,524289,1048576,104792375) ORDER BY source_row_no""")
        equality(
            [list(r) for r in q.fetchall()],
            ref["sentinels"],
            "source order and feedback values",
        )
        if ref["example"]:
            uid, a, b, converted = ref["example"]
            q.execute(
                """SELECT week_no, SUM(IF(watch_seconds>=10,1,0)),
                                SUM(IF(duration_seconds BETWEEN 1 AND 9 AND watch_seconds<10 AND observed_complete,1,0)),
                                SUM(IF(bookmarked,1,0)) FROM dwd_vk_video_exposure
                         WHERE user_id=%s GROUP BY week_no ORDER BY week_no""",
                (uid,),
            )
            rows = {r[0]: r[1:] for r in q.fetchall()}
            equality(
                [rows[0][2], *rows[1], rows[2][2]],
                [0, a, b - a, 0, converted],
                "individual trace",
            )
            results["example_added_and_converted"] = dict(
                user_id=uid,
                w1_standard_views=a,
                w1_expanded_views=b,
                w2_bookmarks=converted,
            )
    results["source_revision"] = json.loads((inputs / "source.json").read_text())[
        "revision"
    ]
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    with record_run("verify", ("verify.py", "build.py")) as record:
        inputs = record.path / "inputs"
        results = doris(reference(args.source, inputs), inputs)
        snapshot = json.dumps(results, ensure_ascii=False, indent=2) + "\n"
        (record.path / "verified.json").write_text(snapshot)
        # Replace the convenience copy atomically, even when two checks finish together.

        with tempfile.NamedTemporaryFile(mode="w", dir=ROOT, delete=False) as out:
            out.write(snapshot)
        Path(out.name).replace(ROOT / "verified.json")
        record.event(
            "reconciled",
            weeks=len(results["weeks"]),
            observed_users=results["observed_users_3w"],
        )
        print(json.dumps(results, ensure_ascii=False))
