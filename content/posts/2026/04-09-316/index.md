---
title: "#316"
date: 2026-04-09T11:02:45
lastmod: 2026-04-09T11:04:15
tags: ["opensource", "alertmanager", "devops"]
cover: "photo_134@09-04-2026_11-02-45.jpg"
telegram_id: 316
telegram_url: "https://t.me/makebreakreflect/316"
---

![](photo_134%4009-04-2026_11-02-45.jpg)

[\#opensource](../../../tags/opensource/) [\#alertmanager](../../../tags/alertmanager/) [\#devops](../../../tags/devops/)

Новости **opensource** мира.

У продукта Alertmanager есть неприятная недоработка.
Все уведомления в Slack он отправляет <u>двумя</u> сообщениями:
- проблема (firing)🔴
- проблема решена (resolved)🟢

Наверняка видели.

В мире шумных уведомлений даже этого много.
По сути 100 алертов порождают 200 сообщений (после их решения), что не очень удобно.
API самого Slack позволяет изменять сообщения, но алертменеджер не умел в это.

Это происходит прежде всего потому, что алертменеджер не хранит стейт алертов, чтобы "запоминать" куда слать обновление по алерту.

При этом аналоги умеют менять сообщение (меняя красный firing на зелёный resolved):
- grafana oncall / IRM
- pagerduty

С появлением GenAI инструментов я захотел исправить эту досадную оплошность, сделал форк алертменеджера, локально всё потестировал и примерно с полгода гонял у себя - работает идеально. (Март 2025)

Затем осмелился и запилил пулл реквест:
<https://github.com/prometheus/alertmanager/pull/4682> (Ноябрь 2025)

Не скрою, пользовался GenAI, но основная идея была моя.
Я на 90% понимаю изменённый код и поведение.

После вялого обсуждения другие, более активные участники, реализовали это в два пулл реквеста:
- <https://github.com/prometheus/alertmanager/pull/4899> (Январь 2026)
- <https://github.com/prometheus/alertmanager/pull/5007> (Февраль 2026)

Само собой после этого мой PR не имеет смысла, я закрыл его. (Февраль 2026)

Вчера, 8 апреля 2026 выпущен новый релиз v0.32.0.
<https://github.com/prometheus/alertmanager/releases/tag/v0.32.0>

<strong>Теперь алертменеджер умеет хранить стейт алертов для слака и менять сообщения - что очень удобно. 🎉</strong>

Всех, кто использует алертменеджер, поздравляю. 
Можете обновлять и радоваться меньшему количеству сообщений и меньшему шуму алертов.

---
Но вам же интересно глянуть, как это работает перед обновлением прода?

Нужен **Bot Token** Slack (`xoxb-...`) со скоупами `chat:write` и `chat:update`.
Важно: <u>работает только с токеном, не с webhook URL.</u>

Положить конфиг в` /tmp/am-test/alertmanager.yml`

```yaml
global:
  resolve_timeout: 1m

route:
  receiver: slack
  group_by: [alertname]
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 12h

receivers:
  - name: slack
    slack_configs:
      - send_resolved: true
        api_url: https://slack.com/api/chat.postMessage
        http_config:
          authorization:
            credentials: xoxb-YOUR-BOT-TOKEN
        channel: '#your-channel'
        update_message: true   # <-- вот эта опция
        title: '{{ .GroupLabels.alertname }} - {{ .Status | toUpper }}'
        text: |
          {{ if eq .Status "firing" }}🔥 *{{ .Alerts.Firing | len }} alert(s) FIRING*{{ else }}✅ *All alerts RESOLVED*{{ end }}

          {{ range .Alerts }}• {{ if .Annotations.summary }}{{ .Annotations.summary }}{{ else }}{{ .Labels.alertname }}{{ end }}
          {{ end }}
        color: '{{ if eq .Status "firing" }}danger{{ else }}good{{ end }}'
```


Запустить alertmanager v0.32.0 через Docker:

```bash
mkdir -p /tmp/am-test

docker run -d \
  --name am-test \
  -p 9093:9093 \
  -v /tmp/am-test/alertmanager.yml:/etc/alertmanager/alertmanager.yml \
  -v /tmp/am-test/data:/alertmanager \
  prom/alertmanager:v0.32.0
```


Стрельнуть алертом:

```bash
curl -X POST http://localhost:9093/api/v2/alerts \
  -H 'Content-Type: application/json' \
  -d '[{
    "labels": {"alertname": "TestAlert", "severity": "warning"},
    "annotations": {"summary": "This is a test alert - will resolve in the same message"}
  }]'
```


Подождать ~10–15 секунд - в Slack появится сообщение с 🔴.

Зарезолвить:

```bash
curl -X POST http://localhost:9093/api/v2/alerts \
  -H 'Content-Type: application/json' \
  -d '[{
    "labels": {"alertname": "TestAlert", "severity": "warning"},
    "annotations": {"summary": "This is a test alert - will resolve in the same message"},
    "endsAt": "'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"
  }]'
```


Подождать ~10 секунд - **то же самое сообщение** изменится на 🟢. 
Нового сообщения не будет!

Поздравляю всех с таким мелким, но приятным обновлением.
