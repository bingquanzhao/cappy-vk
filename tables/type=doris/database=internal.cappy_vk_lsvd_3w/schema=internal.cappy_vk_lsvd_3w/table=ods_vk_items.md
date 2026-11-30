---
name: ods_vk_items
description: VK-LSVD 原始视频元数据快照，每行一个视频。
type: table
---

# ods_vk_items

## Description

VK-LSVD 原始视频元数据快照，每行一个视频

## Columns (4)

- item_id (int, "匿名短视频 ID，跨数据文件保持一致")
- author_id (int, "视频所属作者的匿名 ID，跨数据文件保持一致")
- duration (smallint, "视频时长，单位为秒")
- train_interactions_rank (int, "按整个训练期的交互次数对视频排序，用于抽样，排名数值越小表示交互越多")

## 说明

`item_id` 和 `author_id` 是匿名化后的稳定整数 ID，跨数据文件与 split 保持一致，源数据不提供逆向映射。

字段定义与来源见 [VK-LSVD 数据说明](https://huggingface.co/datasets/deepvk/VK-LSVD#data-description)。
