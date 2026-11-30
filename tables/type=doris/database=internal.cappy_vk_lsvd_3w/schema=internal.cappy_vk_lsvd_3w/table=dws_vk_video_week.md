---
name: dws_vk_video_week
description: 视频周表现汇总，每行一个视频在一个相对周内的展示、观看和反馈计数。
type: table
---

# dws_vk_video_week

**Dataset:** `internal.cappy_vk_lsvd_3w`

## Description

视频周表现汇总，每行一个视频在一个相对周内的展示、观看和反馈计数

**Row count:** 10,504,082

## Columns (14)

- week_no (tinyint, "入仓时从 week_XX 文件名提取的相对周序号，也是按周分区的键")
- item_id (int, "匿名短视频 ID，跨数据文件保持一致")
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

一个有展示的视频每周一行，按 `item_id` 关联视频维度可获得作者和时长段。次数可以沿视频维度汇总，内容比率的权重分别见[完播率](metrics/viewing/completion-rate.md)和[内容收藏率](metrics/feedback/bookmark-rate.md)。

本表缺少用户 ID。统计[作者触达人数](metrics/audience/reach.md)需要读取带 `author_id` 和 `user_id` 的展示明细。与用户周表只按周连接会放大次数。
