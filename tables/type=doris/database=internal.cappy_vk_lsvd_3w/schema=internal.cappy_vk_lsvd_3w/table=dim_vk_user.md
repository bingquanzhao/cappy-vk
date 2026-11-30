---
name: dim_vk_user
description: 用户维度，来自 VK-LSVD 用户快照，每行一名用户。
type: table
---

# dim_vk_user

**Dataset:** `internal.cappy_vk_lsvd_3w`

## Description

用户维度，来自 VK-LSVD 用户快照，每行一名用户

**Row count:** 10,000,000

## Columns (5)

- user_id (int, "匿名用户 ID，跨数据文件保持一致")
- age_years (smallint, "用户年龄，单位为岁，数据卡给出的范围为 18 至 70 岁")
- gender_code (smallint, "用户性别编码")
- geo_code (smallint, "用户最常出现的地理位置的匿名编码，数据集共有 80 种位置编码")
- training_activity_rank (int, "按整个训练期的交互次数对用户排序，用于抽样，排名数值越小表示交互越多")

## relations

按年龄或地域拆分人群时，先按观察窗口圈出实际用户，再按 `user_id` 关联本表。全量发布快照也包含窗口内无展示的人。

`training_activity_rank` 的排序使用整个训练期。分析过去某一周时，直接用它作当时的预测特征会引入该周之后的信息。
