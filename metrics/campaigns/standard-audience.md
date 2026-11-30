---
name: standard-audience
description: 三周收藏活动按原规则圈选的原名单人数。
type: metric
---

# 三周收藏活动原名单人数

在 W0 的[触达用户](metrics/audience/reach.md)中，剔除 W0 或 W1 有过收藏的人，得到本次活动的候选人群。在 W1 结束时从候选人中选出当周符合[常规深度观看](metrics/viewing/deep-viewing.md)的用户，去重后为原名单人数。“尚未收藏”的历史范围仅覆盖 W0 和 W1。

可分别构造 W0 触达集合、W0 与 W1 收藏用户的并集、W1 常规深度观看集合，再做排除和求交。活动背景是用真实展示日志回溯：运营在 W1 结束时放宽观看条件，看会多圈出哪些人，以及这些人在 W2 是否收藏过视频。
