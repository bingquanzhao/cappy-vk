---
name: dwd_vk_video_exposure
description: 视频展示明细，每行一次展示及其反馈，可通过相对周序号和源文件行号追溯。
type: table
---

# dwd_vk_video_exposure

**Dataset:** `internal.cappy_vk_lsvd_3w`

## Description

视频展示明细，每行一次展示及其反馈，可通过相对周序号和源文件行号追溯

**Row count:** 298,690,419

## Columns (17)

- week_no (tinyint, "入仓时从 week_XX 文件名提取的相对周序号，也是按周分区的键")
- user_id (int, "匿名用户 ID，跨数据文件保持一致")
- item_id (int, "匿名短视频 ID，跨数据文件保持一致")
- source_row_no (bigint, "入仓时记录的源周文件行号，从 1 开始，按展示时间先后排列")
- author_id (int, "视频所属作者的匿名 ID，跨数据文件保持一致")
- duration_seconds (smallint, "视频时长，单位为秒")
- place_code (smallint, "展示入口的匿名编码，例如信息流、搜索或群组，共 24 种编码")
- platform_code (smallint, "展示所在平台的匿名编码，例如 Android、Web 或 TV，共 11 种编码")
- agent_code (smallint, "浏览器或应用等客户端的匿名编码，共 29 种编码")
- watch_seconds (smallint, "用户在本次展示中观看视频的时长，单位为秒，记录范围为 0 至 255")
- observed_complete (tinyint, "视频时长为 1 至 254 秒时，观看时长达到视频时长为真，未达到为假。视频时长缺失或超出该范围为 NULL")
- liked (tinyint, "本次展示中用户是否点赞")
- disliked (tinyint, "本次展示中用户是否点踩")
- shared (tinyint, "本次展示中用户是否分享视频")
- bookmarked (tinyint, "本次展示中用户是否收藏视频")
- clicked_author (tinyint, "本次展示中用户是否打开作者主页")
- opened_comments (tinyint, "本次展示中用户是否打开评论区")

## relations

一行记录一次展示。用 `(week_no, source_row_no)` 唯一定位一行，行号从每周文件起点重新计数。同一用户不同展示的先后可按这两个字段排序。

观看和反馈共享一条展示记录，行为标记没有各自的时间戳。按顺序分析行为时查[有序漏斗各步人数](metrics/funnels/step-users.md)。需要按入口拆分、临时修改观看阈值或解释个人为何入选时使用本表。

`place_code` 和 `platform_code` 分别使用[展示入口字典](metrics/dimensions/place.md)和[展示平台字典](metrics/dimensions/platform.md)解释，`agent_code` 保留源编码。
