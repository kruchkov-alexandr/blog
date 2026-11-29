---
title: "\"хей Алекс, у нас закончилась демо версия Backup radar, теперь они хотят денег…"
date: 2025-02-13T10:27:02
lastmod: 2025-02-13T10:30:23
tags: ["aws"]
telegram_id: 64
telegram_url: "https://t.me/makebreakreflect/64"
---

<em>"хей Алекс, у нас закончилась демо версия</em> Backup radar<em>, теперь они хотят денег. Сможешь сделать аналог на AWS? Но денег и часов на задачу на один час. Нам просто надо ежедневно получать уведомления, что у нас успешно создаются бекапы. Сами снепшоты/бекапы создаются".</em>

Ну один час, так один час.
`EventBridge` в чистом виде неудобен, я дольше буду читать про типы сорсов и полей, занимаясь фильтрацией.

1) Используем популярный модуль **ИЛИ** пилим те же ресурсы в чистом терраформе.
Выбор каждого.
- пример с модулем

```shell
module "aws-backup-notifications" {
  source                   = "terraform-aws-modules/notify-slack/aws"
  version                  = "6.5.1"
  sns_topic_name           = "aws-backup-notifications"
  recreate_missing_package = false
  slack_webhook_url        = data.sops_file.sops_file.data.slack-webhook-aws-backup-notifications.url"]
  slack_channel            = "aws-backup-daily-notifications"
  lambda_function_name     = "aws-backup-notifications"
  slack_username           = "AWS Health Event"
}
```

- пример без модуля будет нечто типа того (в попытке обезличить мог чушь написать, но на то он и пример).
<https://gist.github.com/kruchkov-alexandr/e9139d60658175a5a91c186bd7e0f6b3>

Ок теперь у нас есть лямбда, роли, пермишны, SNS топик.
При отправке мессаджа в SNS лямбда отправляет сообщение с метаданными в Slack.

2) Теперь нам надо научиться подписываться на события:

```
# RDS and DocumentDB cluster snapshot events

resource "aws_db_event_subscription" "db_snapshot_events" {
  name             = "aws-backup-notifications"
  sns_topic        = "arn:aws:sns:us-east-1:${data.aws_caller_identity.this.account_id}:aws-backup-notifications"
  source_type      = "db-cluster-snapshot"
  event_categories = []
  source_ids       = []
  enabled          = true
}
```


Если нам надо ещё и по Redis, то в существующих ресурсах добавить

```
resource "aws_elasticache_replication_group" "this" {
...
  notification_topic_arn = "arn:aws:sns:us-east-1:${data.aws_caller_identity.this.account_id}:aws-backup-notifications"
...
}
```


Ок, делаем вручную снепшот, видим мессаджи в Slack - задача выполнена.

4) Так, сообщение от Redis(ElastiCache) короткое и удобно читать в слаке, а вот через лямбду некрасивое и много лишней метаданных, давайте порежем лямбду... 

<em>oh wait,</em> а час и закончился, сдаём как есть<span class="ce" data-ce="b827b25d6e1a.webm">🤣</span>.

Кому хочется красоты и лаконичности, тот знает прайс.

5) Не забываем напомнить заказчику не мьютить сразу новый слак канал `#aws-backup-daily-notifications` <span class="ce" data-ce="36894152b41f.webm">😁</span>

[\#aws](../../../tags/aws/)
