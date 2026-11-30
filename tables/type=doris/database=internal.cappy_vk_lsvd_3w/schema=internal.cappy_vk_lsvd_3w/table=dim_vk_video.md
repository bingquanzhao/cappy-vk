---
name: dim_vk_video
description: 视频维度，来自 VK-LSVD 视频快照，每行一个视频。
type: table
---

# dim_vk_video

**Dataset:** `internal.cappy_vk_lsvd_3w`

## Description

视频维度，来自 VK-LSVD 视频快照，每行一个视频

**Row count:** 19,627,601

## Columns (4)

- item_id (int, "匿名短视频 ID，跨数据文件保持一致")
- author_id (int, "视频所属作者的匿名 ID，跨数据文件保持一致")
- duration_seconds (smallint, "视频时长，单位为秒")
- training_popularity_rank (int, "按整个训练期的交互次数对视频排序，用于抽样，排名数值越小表示交互越多")

## relations

视频元数据来自单一发布快照。按视频时长段或作者分析时，用 `item_id` 关联视频周表。一个作者可有多个视频，统计[作者触达人数](metrics/audience/reach.md)时需从包含用户 ID 的展示明细圈选。

`training_popularity_rank` 取自整个训练期。分析某一周的热门视频时，按该周的展示或反馈记录排名。
