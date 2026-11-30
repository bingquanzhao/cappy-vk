---
name: ads_vk_user_tag_week
description: 周用户标签集合，每行对应一个相对周、一个标签和一个规则版本。
type: table
---

# ads_vk_user_tag_week

**Dataset:** `internal.cappy_vk_lsvd_3w`

## Description

周用户标签集合，每行对应一个相对周、一个标签和一个规则版本

**Row count:** 18

## Columns (4)

- week_no (tinyint, "入仓时从 week_XX 文件名提取的相对周序号，也是按周分区的键")
- tag_code (varchar, "用户标签代码")
- rule_version (smallint, "生成此标签时使用的规则版本号")
- members (bitmap, "本周满足指定标签及版本条件的去重用户 ID 集合，以 Doris Bitmap 存储")

## relations

一行对应一个 `(week_no, tag_code, rule_version)`，`members` 是用户 ID 的 Bitmap。选择标签时限定周和版本。v1 标签对应以下指标文件。

| 标签编码 | 成员口径 |
| --- | --- |
| `reached` | [触达](metrics/audience/reach.md) |
| `bookmarked` | [收藏人数](metrics/feedback/bookmark-users.md) |
| `deep_viewer` | [深度观看](metrics/viewing/deep-viewing.md) |
| `author_visitor` | [打开作者主页人数](metrics/feedback/author-click-users.md) |
| `shared` | [分享人数](metrics/feedback/share-users.md) |
| `negative_feedback` | [点踩人数](metrics/feedback/dislike-users.md) |

集合计数见[标签人数](metrics/audience/tag-size.md)、[合并](metrics/audience/union.md)、[重叠](metrics/audience/overlap.md)和[独有](metrics/audience/exclusive.md)。临时条件超出现有标签和周汇总的粒度时，从展示明细圈选，再与现有集合组合。
