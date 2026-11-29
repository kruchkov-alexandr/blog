---
title: "Есть база данных AWS RDS(8.0.mysql_aurora.3.08.0) + RDS Proxy"
date: 2025-02-04T15:56:52
lastmod: 2025-02-04T15:58:25
tags: ["aws", "observability", "cloudwatch"]
telegram_id: 55
telegram_url: "https://t.me/makebreakreflect/55"
---

Есть база данных AWS RDS(`8.0.mysql_aurora.3.08.0`) + RDS Proxy.
К базе подключено N клиентов-приложений. Допустим их 10. Все подключены через прокси.

Появилась задача понять "*кто из приложений кушает больше всего коннекшнов и отобразить это на графике*".

Большее обсервабилити, большая детализация. Больше SRE<span class="ce" data-ce="7d99aae87345.webm">👏</span>
Однако штатно таких метрик не существует(ну или же я просто не нашёл).
Вариант с лямбдой и 

```sql
SELECT usename, count(*) 
FROM pg_stat_activity 
GROUP BY usename;
```

Мне показался туповатым.

❕Я не знаю как это делают правильные инженеры, опишу свой вариант решения, который сделал в выходные.

- создаем в базе данных 10 новых пользователей с нужными правами
- добавляем креды новых юзеров в secret manager
- добавляем аксесс этих юзеров на RDS proxy кредами из secret manager

```go
resource "aws_db_proxy" "this" {
...
  auth {
    auth_scheme               = "SECRETS"
    iam_auth                  = "DISABLED"
    client_password_auth_type = "MYSQL_NATIVE_PASSWORD"
    secret_arn                = aws_secretsmanager_secret.user1_credentials.arn
  }
  auth {
    auth_scheme               = "SECRETS"
    iam_auth                  = "DISABLED"
    client_password_auth_type = "MYSQL_NATIVE_PASSWORD"
    secret_arn                = aws_secretsmanager_secret.user2_credentials.arn
  }
...
}
```


- создаем новые rds proxy endpoint для <u>каждого</u> из приложений/юзера

```shell
resource "aws_db_proxy_endpoint" "this" {
...
  db_proxy_endpoint_name = "${var.project}-${var.environment}-user1"
  target_role            = "READ_WRITE"
...
}
```


```shell
resource "aws_db_proxy_endpoint" "this" {
...
  db_proxy_endpoint_name = "${var.project}-${var.environment}-user2"
  target_role            = "READ_WRITE"
...
}
```

- переключаем каждое из приложение на свой собственный  RDS proxy endpoint через переменные окружения

Отлично, теперь у нас каждый микросервис подключен к отдельному RDS proxy endpoint с отдельными кредами.
Теперь идём в AWS CloudWatch в Dashboards.
У нас есть метрики и мы их можем смело раскинуть по каждому из RDS proxy Endpoint

```
- ClientConnections 
- DatabaseConnections 
- AvailableConnectionPercent
- ConnectionAttempts
- QueryRequests
- QueryRequestsPerSec
```

Смело строим графики и видим все интересующие параметры по каждому пользователю/приложению.

<u>Итог:</u>
На выходе у нас дашборд, который показывает массу деталей по <u>конкретно каждому юзеру/приложению</u>, что очень важно понять например кто больше делает нагрузки на БД.

<u>Дополнительно:</u>
- перед реализацией не забывайте про ограничения:
<https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Limits.html>
- всё тоже самое можно сделать создав несколько RDS proxy для каждого приложения, но <u>и платить придётся сильно больше</u>
- есть вы подключили в своей Grafana datasource=CloudWatch, то он пока не умеет выводить метрики дименшна по endpoint, только по отдельным RDS proxy. Пока красивые графики только в CloudWatch Dashboard.

[\#AWS](../../../tags/aws/) [\#observability](../../../tags/observability/) [\#cloudwatch](../../../tags/cloudwatch/)
