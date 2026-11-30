---
name: activity
description: 指定窗口内做过约定行为的去重用户数（V1 口径）。
type: metric
---

# 活跃

“活跃人数”指指定窗口内做过约定行为的去重用户数。先确定哪种行为算活跃。提问只说“活跃”、报表也没有指定口径时，先确认要看观看还是某种互动。

**观看活跃人数**按本周至少有一次观看时长大于 0 秒的用户计算。一次观看即可入选。下面的 SQL 给出各周的观看活跃人数。

```sql
SELECT week_no, SUM(IF(positive_watches > 0, 1, 0)) AS active_viewers
FROM dws_vk_user_week
GROUP BY week_no
ORDER BY week_no;
```

**互动活跃人数**按业务方指定的动作统计。例如，当约定为“点赞或收藏”时，在指定窗口取两类用户的并集，同一用户完成两种动作仍只计一人。回答时写出采用的行为和窗口。登录或启动活跃需要相应的事件日志。
