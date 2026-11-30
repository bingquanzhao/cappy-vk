---
name: ods_vk_users
description: VK-LSVD 原始用户元数据快照，每行一名用户。
type: table
---

# ods_vk_users

## Description

VK-LSVD 原始用户元数据快照，每行一名用户

## Columns (5)

- user_id (int, "匿名用户 ID，跨数据文件保持一致")
- age (smallint, "用户年龄，单位为岁，数据卡给出的范围为 18 至 70 岁")
- gender (smallint, "用户性别编码")
- geo (smallint, "用户最常出现的地理位置的匿名编码，数据集共有 80 种位置编码")
- train_interactions_rank (int, "按整个训练期的交互次数对用户排序，用于抽样，排名数值越小表示交互越多")

## 说明

`user_id`、`geo`、`gender` 等分类字段是匿名化后的稳定整数 ID 或编码，跨数据文件与 split 保持一致，源数据不提供逆向映射。

字段定义与来源见 [VK-LSVD 数据说明](https://huggingface.co/datasets/deepvk/VK-LSVD#data-description)。
