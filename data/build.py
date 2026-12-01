"""Rebuild the three-week detail fact, two weekly aggregates and the audience mart."""

import argparse

from run_history import record_run
from settings import connection

WEEKS = (85_386_270, 104_792_375, 108_511_774)
GRAINS = (("dws_vk_user_week", "user_id"), ("dws_vk_video_week", "item_id"))


DETAIL_SQL = """INSERT OVERWRITE TABLE dwd_vk_video_exposure PARTITION (p{week:02d}) (
    week_no, user_id, item_id, source_row_no, author_id, duration_seconds, place_code,
    platform_code, agent_code, watch_seconds, observed_complete, liked, disliked, shared,
    bookmarked, clicked_author, opened_comments
)
SELECT e.week_no, e.user_id, e.item_id, e.source_row_no, v.author_id, v.duration_seconds,
       e.place, e.platform, e.agent, e.timespent,
       CASE WHEN v.duration_seconds BETWEEN 1 AND 254 THEN e.timespent >= v.duration_seconds END,
       e.`like`, e.dislike, e.share, e.bookmark, e.click_on_author, e.open_comments
FROM ods_vk_interactions e
LEFT JOIN dim_vk_video v ON v.item_id = e.item_id
WHERE e.week_no = {week}
"""

AGGREGATE_WEEK_SQL = """INSERT OVERWRITE TABLE {table} PARTITION (p{week:02d}) (
    week_no, {entity}, exposures, positive_watches, watch_seconds, watches_10s,
    observed_completions, measurable_completions, likes, dislikes, shares, bookmarks,
    author_clicks, comment_opens
)
SELECT week_no, {entity}, COUNT(*), SUM(IF(watch_seconds > 0, 1, 0)), SUM(watch_seconds),
       SUM(IF(watch_seconds >= 10, 1, 0)),
       SUM(IF(observed_complete, 1, 0)), COUNT(observed_complete),
       SUM(IF(liked, 1, 0)), SUM(IF(disliked, 1, 0)), SUM(IF(shared, 1, 0)),
       SUM(IF(bookmarked, 1, 0)), SUM(IF(clicked_author, 1, 0)), SUM(IF(opened_comments, 1, 0))
FROM dwd_vk_video_exposure
WHERE week_no = {week}
GROUP BY week_no, {entity}
"""

MATERIALIZE_BITMAPS_SQL = """INSERT OVERWRITE TABLE ads_vk_user_tag_week PARTITION (p{week:02d}) (
    week_no, tag_code, rule_version, members
)
SELECT week_no, 'reached', 1, BITMAP_UNION(IF(exposures > 0, TO_BITMAP(user_id), BITMAP_EMPTY()))
FROM dws_vk_user_week WHERE week_no = {week} GROUP BY week_no
UNION ALL
SELECT week_no, 'bookmarked', 1, BITMAP_UNION(IF(bookmarks > 0, TO_BITMAP(user_id), BITMAP_EMPTY()))
FROM dws_vk_user_week WHERE week_no = {week} GROUP BY week_no
UNION ALL
SELECT week_no, 'deep_viewer', 1, BITMAP_UNION(IF(watches_10s >= 3, TO_BITMAP(user_id), BITMAP_EMPTY()))
FROM dws_vk_user_week WHERE week_no = {week} GROUP BY week_no
UNION ALL
SELECT week_no, 'author_visitor', 1, BITMAP_UNION(IF(author_clicks > 0, TO_BITMAP(user_id), BITMAP_EMPTY()))
FROM dws_vk_user_week WHERE week_no = {week} GROUP BY week_no
UNION ALL
SELECT week_no, 'shared', 1, BITMAP_UNION(IF(shares > 0, TO_BITMAP(user_id), BITMAP_EMPTY()))
FROM dws_vk_user_week WHERE week_no = {week} GROUP BY week_no
UNION ALL
SELECT week_no, 'negative_feedback', 1, BITMAP_UNION(IF(dislikes > 0, TO_BITMAP(user_id), BITMAP_EMPTY()))
FROM dws_vk_user_week WHERE week_no = {week} GROUP BY week_no
"""


def run(weeks):
    weeks = list(weeks)
    with (
        record_run("build", ("build.py",), weeks=weeks) as record,
        connection() as db,
        db.cursor() as cur,
    ):
        cur.execute("SET query_timeout=1500")
        for table, key, expected in (
            ("ods_vk_items", "item_id", 19_627_601),
            ("ods_vk_users", "user_id", 10_000_000),
        ):
            cur.execute(f"SELECT COUNT(*), COUNT(DISTINCT {key}) FROM {table}")
            rows, keys = cur.fetchone()
            record.event(
                "dimension_counts",
                table=table,
                rows=rows,
                distinct_keys=keys,
                expected=expected,
            )
            if (rows, keys) != (expected, expected):
                raise ValueError(f"Missing or duplicate dimension keys in {table}")
        for week in weeks:
            expected = WEEKS[week]
            cur.execute(
                "SELECT COUNT(*) FROM ods_vk_interactions WHERE week_no=%s", (week,)
            )
            rows = cur.fetchone()[0]
            record.event("source_week", week=week, rows=rows, expected=expected)
            if rows != expected:
                raise ValueError(f"ODS week {week} differs from the pinned snapshot")
            record.execute(cur, week, "dwd_vk_video_exposure", DETAIL_SQL)
            cur.execute(
                """SELECT COUNT(*), COUNT(author_id), MIN(source_row_no), MAX(source_row_no),
                          BITMAP_UNION_COUNT(TO_BITMAP(source_row_no))
                          FROM dwd_vk_video_exposure WHERE week_no=%s""",
                (week,),
            )
            observed = cur.fetchone()
            record.event(
                "detail_counts",
                week=week,
                rows=observed[0],
                matched_videos=observed[1],
                first_row=observed[2],
                last_row=observed[3],
                distinct_rows=observed[4],
            )
            if observed != (expected, expected, 1, expected, expected):
                raise ValueError(
                    f"Week {week}: detail grain or video dimension coverage differs: {observed}"
                )
            print(f"Week {week}: validated {expected} detail rows", flush=True)
            for table, entity in GRAINS:
                record.execute(cur, week, table, AGGREGATE_WEEK_SQL, entity=entity)
                cur.execute(
                    f"SELECT SUM(exposures), COUNT(*) FROM {table} WHERE week_no=%s",
                    (week,),
                )
                exposures, keys = cur.fetchone()
                record.event(
                    "aggregate_counts",
                    week=week,
                    table=table,
                    exposures=int(exposures),
                    rows=keys,
                )
                if exposures != expected:
                    raise ValueError(
                        f"Week {week}: {table} covers {exposures} of {expected} exposures"
                    )
                print(f"Week {week}: {table} has {keys} rows", flush=True)
            cur.execute(
                """SELECT COUNT(*) FROM dws_vk_user_week w
                          LEFT ANTI JOIN dim_vk_user u ON w.user_id=u.user_id WHERE w.week_no=%s""",
                (week,),
            )
            missing_users = cur.fetchone()[0]
            record.event("missing_user_dimension", week=week, rows=missing_users)
            if missing_users:
                raise ValueError(f"Week {week} has users without a dimension record")
            record.execute(
                cur, week, "ads_vk_user_tag_week", MATERIALIZE_BITMAPS_SQL
            )
            cur.execute(
                "SELECT COUNT(*) FROM ads_vk_user_tag_week WHERE week_no=%s", (week,)
            )
            tags = cur.fetchone()[0]
            record.event("tag_count", week=week, rows=tags)
            if tags != 6:
                raise ValueError(f"Week {week} needs six v1 tag sets")
            print(f"Week {week}: six audience tags published", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--week", type=int, choices=range(len(WEEKS)))
    selected = parser.parse_args().week
    run(range(len(WEEKS)) if selected is None else [selected])
