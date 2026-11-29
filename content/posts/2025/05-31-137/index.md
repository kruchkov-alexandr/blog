---
title: "Какой же веб/прокси/реверс-прокси сервер выбрать в 2025 для мелких/простых/пет…"
date: 2025-05-31T13:27:40
lastmod: 2025-05-31T13:31:01
tags: ["caddy", "nginx"]
telegram_id: 137
telegram_url: "https://t.me/makebreakreflect/137"
---

[\#caddy](../../../tags/caddy/) [\#nginx](../../../tags/nginx/)

Какой же веб/прокси/реверс-прокси сервер выбрать в 2025<u> для мелких/простых/пет задач</u>?
Я люблю Caddy последние месяцы. У него много вещей "из коробки" - по <u>дефолту</u>.
Caddy автоматически настраивает HTTPS через Let's Encrypt, в отличие от Nginx, где нужны ручные настройки сертификатов и поддерживает WebSocket без явного указания.
Сильно упрощает жизнь. 

Спросите меня, а чем же упрощение?
Отвечу вам просто двумя файлами конфигурацией с идентичной функциональностью.

- конфиг на `Nginx`

```nginx
server {
    listen 443 ssl http2;
    server_name example.com;
    ssl_certificate /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;
    location / {
        proxy_pass http://127.0.0.1:5003;
        proxy_set_header Host $host;
        # websockets
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
server {
    listen 80;
    server_name example.com;
    if ($host = example.com) {
        return 301 https://$host$request_uri;
    }
    return 404;
}
```


- конфиг на `Caddy`

```
example.com {
    reverse_proxy 127.0.0.1:5003
}
```


Выбор за вами что вам удобнее и проще.

<em>\* не является рекомендацией.
\*\* не тестировалось на хайлоаде, где Nginx обычно эффективнее.
\*\*\* Caddy может потреблять больше ресурсов, чем с Nginx (go-based vs С-based)</em>
