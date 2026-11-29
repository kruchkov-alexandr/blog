---
title: "#54"
date: 2025-02-04T11:11:02
lastmod: 2025-02-04T11:11:36
tags: ["alertmanager", "monitoring"]
cover: "photo_20@04-02-2025_11-11-02.jpg"
telegram_id: 54
telegram_url: "https://t.me/makebreakreflect/54"
---

![](photo_20%4004-02-2025_11-11-02.jpg)

Очень важный апдейт со стороны let's encrypt. 
<https://letsencrypt.org/2025/01/22/ending-expiration-emails/>
Надеюсь, что у всех настроен мониторинг и алертинг протухшести сертификатов.
<u>Пример</u> на базе `nginx ingress controller` + `alertmanager` для `kubernetes`:

```
      rules:
        - alert: SSLexpiresSoon
          expr: nginx_ingress_controller_ssl_expire_time_seconds - time() <= 7 * 24 * 60 * 60
          annotations:
            summary: "SSL for `{{ $labels.host }}` expires in {{ .Value | humanizeDuration }}"
```

Так же не забывайте смотреть и в другие места, например сертменеджер.
Можно украсть у <https://github.com/monitoring-mixins/website/blob/master/assets/cert-manager/alerts.yaml> 
Всегда краду алёрты.

[\#alertmanager](../../../tags/alertmanager/) [\#monitoring](../../../tags/monitoring/)
