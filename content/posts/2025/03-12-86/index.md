---
title: "scaleOnInFlight - Indication of whether or not to include in-flight messages…"
date: 2025-03-12T11:46:13
lastmod: 2025-03-12T11:51:23
tags: ["aws", "eks", "sqs", "costoptimization"]
telegram_id: 86
telegram_url: "https://t.me/makebreakreflect/86"
---

![](photo_33%4012-03-2025_11-46-13.jpg)

![](photo_34%4012-03-2025_11-46-13.jpg)

![](photo_35%4012-03-2025_11-46-13.jpg)

[\#aws](../../../tags/aws/) [\#eks](../../../tags/eks/) [\#sqs](../../../tags/sqs/) [\#CostOptimization](../../../tags/costoptimization/)
`
scaleOnInFlight` - Indication of whether or not to include in-flight messages when calculating the number of SQS messages. (default: true, Optional)

Благодаря точной настройке мы неслабо  экономим:
- во время нагрузки мы не скейлим так много реплик
- нет большого лишнего скейла реплик - нет и скейла нод кластера AWS EKS
- нет скейла нод - платим серьёзно меньше

Всего один параметр и в разы снижаем нагрузку и косты.

❕Прежде чем делать подобное, уточните у девелоперов и бизнеса - подойдёт ли это вам и продукту. 
Не все процессинги можно переключить только на инфлайт режим.

Полный пример манифеста(код в телеге неудобно читать).
<https://gist.github.com/kruchkov-alexandr/e6328137107e49c6a5e7c05c40851680>
