---
name: ods_vk_interactions
description: VK-LSVD 原始交互日志，每行表示向一名用户展示一个视频及其观看和反馈。
type: table
---

# ods_vk_interactions

## Description

VK-LSVD 原始交互日志，每行表示向一名用户展示一个视频及其观看和反馈

## Columns (14)

- week_no (tinyint, "入仓时从 week_XX 文件名提取的相对周序号，也是按周分区的键")
- user_id (int, "匿名用户 ID，跨数据文件保持一致")
- item_id (int, "匿名短视频 ID，跨数据文件保持一致")
- source_row_no (bigint, "入仓时记录的源周文件行号，从 1 开始，按展示时间先后排列")
- place (smallint, "展示入口的匿名编码，例如信息流、搜索或群组，共 24 种编码")
- platform (smallint, "展示所在平台的匿名编码，例如 Android、Web 或 TV，共 11 种编码")
- agent (smallint, "浏览器或应用等客户端的匿名编码，共 29 种编码")
- timespent (smallint, "用户在本次展示中观看视频的时长，单位为秒，记录范围为 0 至 255")
- like (tinyint, "本次展示中用户是否点赞")
- dislike (tinyint, "本次展示中用户是否点踩")
- share (tinyint, "本次展示中用户是否分享视频")
- bookmark (tinyint, "本次展示中用户是否收藏视频")
- click_on_author (tinyint, "本次展示中用户是否打开作者主页")
- open_comments (tinyint, "本次展示中用户是否打开评论区")

## 说明

每行是一次站内视频展示，记录展示上下文、观看时长和反馈。源数据中同一 `(user_id, item_id)` 对没有重复展示。

源文件按周组织（`week_XX.parquet`），文件内各行按时间递增；`week_no` 和 `source_row_no` 由入仓时补入，可据此还原同一用户的展示先后。

所有分类字段（`user_id`、`item_id`、`place`、`platform`、`agent`）都是匿名化后的稳定整数 ID，跨数据文件与 split 保持一致，源数据不提供逆向映射。发布方按时间顺序划分 train / validation / test，本项目使用其中 train 子样本的前三个相对周。

字段定义与来源见 [VK-LSVD 数据说明](https://huggingface.co/datasets/deepvk/VK-LSVD#data-description)。
