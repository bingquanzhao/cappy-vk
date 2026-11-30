---
name: metrics-index
description: metrics/ 目录的完整索引，按业务主题列出全部指标、维度字典和查询示例。
---

# 指标目录

先按业务问题选择主题，再查看指标的观察窗口、统计单位和计算方法。本页索引 `metrics/` 下的全部文件；指标与维度文件的 frontmatter 均包含 `name`、`description` 和 `type`。

## 人群与标签

| 指标 | 说明 |
| --- | --- |
| [展示次数](metrics/audience/impressions.md) | 窗口内每条视频展示计一次的总次数。 |
| [触达](metrics/audience/reach.md) | 指定观察窗口内至少收到过一次站内视频展示的去重用户数。 |
| [活跃 V2](metrics/audience/acticity_V2.md) | 指定窗口内做过约定行为的去重用户数（V2 口径）。 |
| [活跃](metrics/audience/activity.md) | 指定窗口内做过约定行为的去重用户数（V1 口径）。 |
| [标签人数](metrics/audience/tag-size.md) | 指定周、标签和版本下成员集合的去重用户数。 |
| [人群合并人数](metrics/audience/union.md) | 至少出现在一份名单中的去重用户数。 |
| [人群重叠人数](metrics/audience/overlap.md) | 同时属于两份人群名单的去重用户数。 |
| [人群独有人数](metrics/audience/exclusive.md) | 属于名单 A 且不属于名单 B 的去重用户数。 |
| [强作者偏好用户占比](metrics/audience/strong-creator-affinity-rate.md) | 有效观看集中在少数偏好作者身上的用户占有观看记录用户的比例。 |

## 观看与内容表现

| 指标 | 说明 |
| --- | --- |
| [获得展示的视频数](metrics/viewing/observed-videos.md) | 窗口内至少获得一次展示的不同视频数。 |
| [观看次数](metrics/viewing/positive-watches.md) | 观看时长大于 0 秒的展示次数。 |
| [有效观看次数](metrics/viewing/effective-views.md) | 观看时长达到或超过 10 秒的展示次数（常规周报口径）。 |
| [有效观看人数](metrics/viewing/effective-viewers.md) | 至少有一次常规有效观看的去重用户数。 |
| [深度观看](metrics/viewing/deep-viewing.md) | 同一周内至少有 3 次常规有效观看的去重用户数。 |
| [总观看时长](metrics/viewing/watch-time.md) | 窗口内各次展示观看秒数的总和。 |
| [人均观看时长](metrics/viewing/watch-time-per-user.md) | 总观看时长除以目标人群去重人数，单位为秒/人。 |
| [次均观看时长](metrics/viewing/watch-time-per-exposure.md) | 总观看时长除以展示次数，单位为秒/次。 |
| [可判定完播展示数](metrics/viewing/measurable-exposures.md) | 视频时长在 1 至 254 秒内、可判定完播的展示数。 |
| [完播次数](metrics/viewing/completions.md) | 观看时长达到或超过视频时长的展示次数。 |
| [内容完播率](metrics/viewing/completion-rate.md) | 完播次数除以可判定完播展示数。 |
| [周爆款视频（Demo 试用口径）](metrics/viewing/weekly-breakout-video.md) | 当周同时达到观看、点赞和收藏或分享门槛的爆款视频与作者。 |

## 互动反馈

| 指标 | 说明 |
| --- | --- |
| [点赞次数](metrics/feedback/like-count.md) | liked 为真的展示记录数。 |
| [点赞人数](metrics/feedback/like-users.md) | 至少点赞过一次的去重用户数。 |
| [点踩次数](metrics/feedback/dislike-count.md) | disliked 为真的展示记录数。 |
| [点踩人数](metrics/feedback/dislike-users.md) | 至少点踩过一次的去重用户数。 |
| [分享次数](metrics/feedback/share-count.md) | shared 为真的展示记录数。 |
| [分享人数](metrics/feedback/share-users.md) | 至少分享过一次的去重用户数。 |
| [收藏次数](metrics/feedback/bookmark-count.md) | bookmarked 为真的展示记录数。 |
| [收藏人数](metrics/feedback/bookmark-users.md) | 至少收藏过一次的去重用户数。 |
| [打开作者主页次数](metrics/feedback/author-click-count.md) | 从展示进入作者主页的次数。 |
| [打开作者主页人数](metrics/feedback/author-click-users.md) | 至少打开过一次作者主页的去重用户数。 |
| [打开评论区次数](metrics/feedback/comment-open-count.md) | 打开评论区的展示记录数。 |
| [打开评论区人数](metrics/feedback/comment-open-users.md) | 至少打开过一次评论区的去重用户数。 |
| [内容收藏率](metrics/feedback/bookmark-rate.md) | 收藏次数除以同一内容范围的展示次数。 |

## 回访与留存

| 指标 | 说明 |
| --- | --- |
| [回访人数](metrics/retention/returning-users.md) | 起始周与目标周都触达的去重用户数，允许中间周缺席。 |
| [连续留存人数](metrics/retention/continuous-users.md) | 起始周至目标周每周都触达的去重用户数。 |
| [周留存率](metrics/retention/retention-rate.md) | 目标周回访人数占起始周触达人数的比例。 |
| [沉默核心用户有效回流率](metrics/retention/dormant-core-user-reactivation-rate.md) | 沉默核心用户短暂沉默后恢复观看习惯的比例。 |

## 有序漏斗

| 指标 | 说明 |
| --- | --- |
| [有序漏斗各步人数](metrics/funnels/step-users.md) | 按顺序完成有序漏斗各步的去重用户数。 |
| [相邻步骤转化率](metrics/funnels/step-conversion-rate.md) | 第 k 步到达人数除以第 k−1 步到达人数。 |
| [漏斗整体转化率](metrics/funnels/overall-conversion-rate.md) | 末步到达人数除以第一步到达人数。 |

## 趋势与相关性

| 指标 | 说明 |
| --- | --- |
| [有效观看率与次周收藏分享率的变化相关性](metrics/trends/viewing-feedback-lag-correlation.md) | 用户有效观看率变化与次周收藏分享率变化的相关性。 |

## 活动指标

三周收藏活动按历史日志回溯圈选和后续表现：W1 结束时放宽短视频观看条件，比较原名单、放宽名单、净新增名单，以及它们在 W2 的后续收藏。

| 指标 | 说明 |
| --- | --- |
| [活动有效观看次数](metrics/campaigns/effective-views.md) | 活动期间常规有效观看与 1–9 秒短片完播取并集的观看次数。 |
| [三周收藏活动原名单人数](metrics/campaigns/standard-audience.md) | 三周收藏活动按原规则圈选的原名单人数。 |
| [三周收藏活动放宽名单人数](metrics/campaigns/expanded-audience.md) | 放宽观看口径后三周收藏活动的名单人数。 |
| [三周收藏活动净新增人数](metrics/campaigns/incremental-audience.md) | 放宽名单扣除原名单后的去重新增人数。 |
| [活动后续收藏人数](metrics/campaigns/converted-users.md) | 名单中在 W2 收藏过视频的去重用户数。 |
| [活动后续收藏率](metrics/campaigns/conversion-rate.md) | 活动后续收藏人数除以名单在 W1 圈选完成时的去重总人数。 |

## 维度字典

| 维度 | 说明 |
| --- | --- |
| [展示入口](metrics/dimensions/place.md) | 短视频展示发生在哪个产品页面的 Demo 入口字典。 |
| [展示平台](metrics/dimensions/platform.md) | 视频展示使用端的 Demo 平台字典。 |

## 查询示例

| 查询 | 说明 |
| --- | --- |
| [ordered-funnel.sql](metrics/queries/ordered-funnel.sql) | 按用户比较第一次有效观看与最后一次收藏的行号，输出各步人数和转化率。 |
| [weekly-retention.sql](metrics/queries/weekly-retention.sql) | 以 W0 为起始人群，计算次周留存率、隔周留存率和连续三周留存。 |
| [weekly-tag-overlap.sql](metrics/queries/weekly-tag-overlap.sql) | 同周作者页访问与分享人群的交集示例。 |

## 维护方式

新增指标时，在所属主题下建一个英文命名的 Markdown 文件，写明适用场景、观察窗口、统计单位和计算方法，frontmatter 补上 `name`、`description` 和 `type: metric`，并在本页加入链接。人数要交代如何去重，比率要写清分子和分母。活动临时调整口径时，在活动指标中引用常规定义并说明改动，周报继续引用常规定义。
