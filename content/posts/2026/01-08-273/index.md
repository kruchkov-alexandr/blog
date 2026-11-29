---
title: "Вот оно"
date: 2026-01-08T09:01:23
lastmod: 2026-01-08T09:28:05
tags: ["cloudfront", "aws", "troubleshooting", "одинденьизжизни"]
telegram_id: 273
telegram_url: "https://t.me/makebreakreflect/273"
---

[\#cloudfront](../../../tags/cloudfront/) [\#aws](../../../tags/aws/) [\#troubleshooting](../../../tags/troubleshooting/) [\#одинденьизжизни](../../../tags/%D0%BE%D0%B4%D0%B8%D0%BD%D0%B4%D0%B5%D0%BD%D1%8C%D0%B8%D0%B7%D0%B6%D0%B8%D0%B7%D0%BD%D0%B8/)

Вот оно.
Два разных SPA с разными static assets в одном CloudFront distribution.
Legacy paths идут на старый bucket, но их` ./static/*` резолвится как` /static/*` и летит на default origin - новый bucket.
А там этих файлов нет.

Классика жанра: симптомы в одном месте, причина в другом. 
Ошибка "Server Error" от JavaScript, а проблема в CloudFront routing.
Логи чистые, метрики зелёные, status code 200 - всё отлично, только ничего не работает.

<u>Для визуалов:</u>

```
ДО (работало):
══════════════════════════════════════════
                CloudFront
                    │
                    ▼
              ┌─────────┐
              │ OLD S3  │  ← всё идёт сюда
              │ bucket  │
              └─────────┘

ПОСЛЕ (сломалось):
══════════════════════════════════════════
                CloudFront
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
  ┌─────────┐             ┌─────────┐
  │ OLD S3  │             │ NEW S3  │ ← default
  │ bucket  │             │ bucket  │
  └─────────┘             └─────────┘
   /welcome*               /* (всё остальное)
   /login-*                включая /static/* ❌
```


Ну или вот так, что не работало (красиво только на ПК):

```
  Browser                     CloudFront                        S3
     |                             |                             |
     |  GET /welcome               |                             |
     |------------- req ---------->|                             |
     |                             |   /welcome* --> OLD bucket  |
     |                             |------------- req ---------->| OLD bucket
     |                             |                             | (app-v1)
     |                             |<------------ res -----------| index.html
     |<----------- res ------------|   HTML + <script>           |
     |                             |                             |
     |  GET /static/js/main.js     |                             |
     |------------- req ---------->|                             |
     |                             |   /* (default) --> NEW      |
     |                             |------------- req ---------->| NEW bucket
     |                             |                             | (app-v2)
     |                             |                             |
     |                             |      main.js NOT FOUND!     |
     |                             |<------------ 404 -----------|
     |                             |                             |
     |                             |   custom_error_response     |
     |                             |   404 --> /index.html       |
     |                             |------------- req ---------->| NEW bucket
     |                             |<------------ res -----------| index.html
     |<----------- res ------------|   HTML (not JS!) WRONG!     | (app-v2!)
     |                             |                             |
     |  "Server Error"             |                             |
     |  JS parser: WTF?!           |                             |
```


<u>Мораль: </u>
Нельзя без дополнительной логики **безопасно** смешать два SPA с разными static assets в одном CloudFront distribution, если они используют пересекающиеся пути (/static/\*) и простой path-based routing.
Относительные пути (./static/...) превращаются в абсолютные (/static/...) и летят на default origin.
И не всегда виноват девопс, что криво пилит редирект или бихейвиор. <span class="ce" data-ce="4a4bfebddf3c.webp">😀</span>

<u>Решения:</u>
- отдельные CloudFront distributions для старого и нового приложения
- Cloudflare Workers / Lambda@Edge для умного роутинга
- добавить /static/\* behavior на старый bucket (но тогда сломается новое приложение)
- не переключать default, тестировать новое приложение *на отдельном домене*

Я выбрал вариант 4 (вроде, уже не помню) и пошёл пить кофе. 

А RFC переписали, убрав требование "*переключить трафик через один CloudFront*".
Иногда лучшее решение - не решать задачу в лоб.
