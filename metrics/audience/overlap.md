---
name: overlap
description: 同时属于两份人群名单的去重用户数。
type: metric
---

# 人群重叠人数

选定两份人群 A、B，统计同时属于两者的去重用户数。先分别固定窗口、标签和版本，再做交集。结果满足“重叠人数 ≤ 较小名单人数”。可运行[同周作者页访问与分享人群的交集示例](../../docs/queries/weekly-tag-overlap.sql)。
