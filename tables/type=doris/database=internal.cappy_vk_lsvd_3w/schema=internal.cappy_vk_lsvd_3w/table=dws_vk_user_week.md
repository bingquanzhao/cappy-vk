---
name: dws_vk_user_week
description: 用户周行为汇总，每行一名用户在一个相对周内的展示、观看和反馈计数。
type: table
---

# dws_vk_user_week

**Dataset:** `internal.cappy_vk_lsvd_3w`

## Description

用户周行为汇总，每行一名用户在一个相对周内的展示、观看和反馈计数

**Row count:** 18,153,500

## Columns (14)

- week_no (tinyint, "入仓时从 week_XX 文件名提取的相对周序号，也是按周分区的键")
- user_id (int, "匿名用户 ID，跨数据文件保持一致")
- exposures (bigint, "展示次数，每条展示明细计一次")
- positive_watches (bigint, "观看时长大于 0 秒的展示次数")
- watch_seconds (bigint, "各次展示的观看时长之和，单位为秒")
- watches_10s (bigint, "观看时长达到或超过 10 秒的展示次数")
- observed_completions (bigint, "视频时长为 1 至 254 秒且观看时长达到或超过视频时长的展示次数")
- measurable_completions (bigint, "视频时长为 1 至 254 秒的展示次数，用作可判定完播率的分母")
- likes (bigint, "发生点赞的展示次数")
- dislikes (bigint, "发生点踩的展示次数")
- shares (bigint, "发生分享的展示次数")
- bookmarks (bigint, "发生收藏的展示次数")
- author_clicks (bigint, "打开作者主页的展示次数")
- comment_opens (bigint, "打开评论区的展示次数")

## relations

每个有展示的用户每周一行，业务键为 `(week_no, user_id)`。按周筛选后可用 `user_id` 关联不同周的人群。指标见[触达](metrics/audience/reach.md)、[回访](metrics/retention/returning-users.md)和[活动后续收藏率](metrics/campaigns/conversion-rate.md)。

入口、展示顺序和新设的单次观看阈值需要回到展示明细。和视频周表只按周连接会放大行数。
