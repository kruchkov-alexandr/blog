---
title: "Однажды меня попросили сделать перенос старого SPA (Single Page…"
date: 2026-01-08T09:01:23
lastmod: 2026-01-08T09:13:40
tags: ["cloudfront", "aws", "troubleshooting", "одинденьизжизни"]
telegram_id: 272
telegram_url: "https://t.me/makebreakreflect/272"
---

[\#cloudfront](../../../tags/cloudfront/) [\#aws](../../../tags/aws/) [\#troubleshooting](../../../tags/troubleshooting/) [\#одинденьизжизни](../../../tags/%D0%BE%D0%B4%D0%B8%D0%BD%D0%B4%D0%B5%D0%BD%D1%8C%D0%B8%D0%B7%D0%B6%D0%B8%D0%B7%D0%BD%D0%B8/)

Однажды меня попросили сделать перенос старого SPA (Single Page Application)-приложения на новый S3 bucket в CloudFront.
Но не просто перенос, а хитрый: часть путей должна идти на новое приложение, а часть - оставаться на старом.
Legacy страницы типа /welcome, /login-start, /login-end пока не переписаны в новом коде, их надо сохранить.
А всё остальное - на свежий `app-v2`.
По сути частичная миграция на новое приложение, не ломая старое.

Казалось бы, что может пойти не так? <span class="ce" data-ce="36894152b41f.webm">😁</span>

Задача звучит просто:
-` /* `      \> новый bucket (app-v2)
- `/welcome*`, `/login-start*`, `/login-end*`, `/help-bot*`      \> старый bucket
- `/assets/*`, `/sdk.js`        \> старый bucket

Открываю Terraform, добавляю новый origin для app-v2 bucket.
Меняю `default_cache_behavior` на новый origin.
Добавляю `ordered_cache_behavior` для legacy путей на старый bucket.
Terraform plan - всё как задумано.
Apply. Жду. Готово.

Иду проверять.
- <https://stage-app.example.com/> - работает, новое приложение грузится. ✅
- <https://stage-app.example.com/?appId=xxx> - работает, редиректит. ✅
- <https://stage-app.example.com/welcome> - ...


```
"Server Error. An unexpected error happened."
```


Чо. <span class="ce" data-ce="0f591c09cfcf.webp">🤡</span>

Первая мысль - кэш CloudFront. Делаю *invalidation*. Жду. Проверяю.
Та же херня.

Вторая мысль - может origin неправильный? 
Проверяю напрямую S3 bucket:

```shell
curl -I "http://stage-app.example.com.s3-website-us-east-1.amazonaws.com/index.html"
HTTP/1.1 200 OK
Content-Type: text/html
Content-Length: 4755
```

Bucket работает. index.html есть. 4755 байт. Всё ок.

Третья мысль - может `custom_error_response` мешает?
В CloudFront есть глобальный обработчик 404 ошибок, который возвращает `/index.html`.
Думаю: "<em>А, наверное S3 возвращает 404, а CloudFront берёт index.html с дефолтного origin!</em>"
Убираю `custom_error_response`. Apply. Проверяю.
Та же херня. Даже хуже - теперь вместо "Server Error" просто "Not found".

Возвращаю `custom_error_response`. Сижу, чешу репу.

Ладно, поехали курлить по-взрослому.

```
curl -sI "https://stage-app.example.com/welcome"
HTTP/2 200
content-type: text/html
x-cache: Hit from cloudfront
```

Стоп. 200? Не 404? CloudFront отдаёт 200 и HTML?
Смотрю body:

```shell
curl -s "https://stage-app.example.com/welcome" | head -20
```

Да, это HTML старого приложения. `webpackJsonstatham@app/web`. Всё верно.
Так почему "Server Error" в браузере?

Если HTML грузится, значит проблема в JavaScript. 
Приложение падает после загрузки.
Открываю DevTools \> Network.

И тут я вижу ЭТО:

```
/static/js/main.a1b2c3d4.chunk.js → content-type: text/html ❌
/static/css/main.e5f6g7h8.chunk.css → content-type: text/html ❌
```

JS файлы возвращают HTML вместо JavaScript. 
Браузер пытается выполнить HTML как JavaScript. 
Приложение падает с "Server Error".
Сука. <span class="ce" data-ce="36894152b41f.webm">😁</span>

Проверяю напрямую S3:

```
curl -sI "http://stage-app.example.com.s3-website-us-east-1.amazonaws.com/static/js/main.a1b2c3d4.chunk.js"
HTTP/1.1 200 OK
Content-Type: text/javascript
Content-Length: 1080675
```

S3 отдаёт правильно! 1MB JavaScript!

А через CloudFront:

```
curl -sI "https://stage-app.example.com/static/js/main.a1b2c3d4.chunk.js"
HTTP/2 200
content-type: text/html
x-cache: Error from cloudfront
```

CloudFront отдаёт HTML. И `x-cache: Error from cloudfront.` Красота.

Теперь понятно что происходит.
Сажусь рисовать на планшете путь запроса (а я всегда рисую).

<u>Проблема:</u>
1. Браузер \> `/welcome`
2. CloudFront матчит `/welcome*` \> origin: OLD bucket
3. S3 не находит файл `/welcome` (это SPA route, не файл)
4. S3 возвращает` error_document = index.html`
5. Браузер получает HTML старого приложения ✅

6. HTML содержит: `<script src="./static/js/main.a1b2c3d4.chunk.js">`
7. Браузер резолвит` ./static/..`. относительно `/welcome`
8. Браузер запрашивает` /static/js/main.a1b2c3d4.chunk.js`

9. CloudFront матчит` /*` (default) \> `origin: app-v2 bucket` ❌
10. В app-v2 bucket **НЕТ** файла main.a1b2c3d4.chunk.js!
11. S3 возвращает 404
12. CloudFront custom\_error\_response \> /index.html
13. Браузер получает index.html (HTML) вместо JavaScript
14. JavaScript парсер: "че за херня, это не JS"
15. Приложение: "Server Error"<span class="ce" data-ce="61bd70b3542a.webm">🐒</span>
