---
name: returning-users
description: 起始周与目标周都触达的去重用户数，允许中间周缺席。
type: metric
---

# 回访人数

固定起始周与目标周，分别取两周的[触达用户](metrics/audience/reach.md)。同时出现在两份名单中的用户各计一人。W0 到 W2 的回访允许用户在 W1 缺席。首次在观察窗口出现只表示样本内首次出现。

[W0 起始人群的周留存示例](metrics/queries/weekly-retention.sql)中的 `returned_w1` 和 `returned_w2` 使用相同的 W0 起始人群。
