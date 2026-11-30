---
name: retention-rate
description: 目标周回访人数占起始周触达人数的比例。
type: metric
---

# 周留存率

在起始周触达的人群中，计算目标周的[回访人数](metrics/retention/returning-users.md)占起始周[触达人数](metrics/audience/reach.md)的比例。起始分母固定，包含之后没有回来的用户。起始人群为空时返回 NULL。业务指定连续留存时，分子改用[连续留存人数](metrics/retention/continuous-users.md)。

[W0 起始人群的周留存示例](metrics/queries/weekly-retention.sql)分别给出次周留存率、隔周留存率和连续三周留存率，单位为百分比。
