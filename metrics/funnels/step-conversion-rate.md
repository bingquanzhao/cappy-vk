---
name: step-conversion-rate
description: 第 k 步到达人数除以第 k−1 步到达人数。
type: metric
---

# 相邻步骤转化率

第 k 步的[到达人数](metrics/funnels/step-users.md)除以第 k−1 步的到达人数。窗口和起始群体相同，分母为零返回 NULL。[观看后收藏的有序漏斗示例](metrics/queries/ordered-funnel.sql)中的 `watch_to_later_bookmark_pct` 表示有效观看用户中后来在另一次展示收藏的人占比。
