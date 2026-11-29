---
title: "Простая заметка исключительно для начинающих инженеров, только приступивших к…"
date: 2025-09-29T11:10:15
lastmod: 2025-09-29T11:11:14
tags: ["grafana"]
telegram_id: 212
telegram_url: "https://t.me/makebreakreflect/212"
---

[\#grafana](../../../tags/grafana/)

Простая заметка исключительно для начинающих инженеров, только приступивших к работе с графаной.
Все опытные инженеры и так знают эту капитан-очевидную информацию. Опытным можно скипнуть.

<em>Где взять дашборды Grafana в 2025, как и с чего начать с нуля.</em>

1) Скачать любой `stack` helm chart
`aenix`, `victoria metrics`, `prometheus`
- просто установить в миникуб/кубер, зайти в графану и откуда слить интересующие дашборды
- удалить `stack`

Если не хочется установить, то просто слить сразу директории и файлы. Пример:

```shell
helm pull oci://ghcr.io/prometheus-community/charts/kube-prometheus-stack --untar
```

Все дашборды лежат в 

```
kube-prometheus-stack/templates/grafana/dashboards-1.14
├── alertmanager-overview.yaml
├── apiserver.yaml
├── cluster-total.yaml
├── controller-manager.yaml
├── etcd.yaml
...
```

Внутри YAML лежит JSON.
<u>Минус варианта:</u>
надо будет ещё и `records` за собой утащить - большая часть дашбордов используют не стандартные метрики.

2) Официальные и community репозитории:
- <https://grafana.com/grafana/dashboards>
- <https://play.grafana.org/dashboards>  (всякие demo, поиском искать по ключевым словам)
- <https://grafana.com/orgs/victoriametrics/dashboards>
- <https://github.com/monitoring-mixins/website/tree/master/assets>
- <https://github.com/dotdc/grafana-dashboards-kubernetes>
- <https://github.com/voidquark/grafana-dashboards>

3) Специфик репозитории. Само собой их больше, тут как пример.
- <https://github.com/tarantool/grafana-dashboard>
- <https://github.com/cloudnative-pg/grafana-dashboards>
- <https://github.com/percona/grafana-dashboards>
- <https://github.com/temporalio/dashboards>

4) Просто по тегам гитхаба (обычно по звёздам сортировать и брать нужное)
- <https://github.com/topics/grafana-dashboards>

5) GitHub поиск:
- Поиск по метрике (например, `nginx_ingress_controller_requests`, `node_load5`, `trino_failuredetector_HeartbeatFailureDetector_ActiveCount` etc.)
- Фильтрация по "`dashboard`" и "`json`"
- Сортировка по звёздам, дате, популярности
- Вытаскивать нужные `.json` и импорт к себе
Пример: <https://github.com/search?q=rate%28nginx_ingress_controller_requests+language%3AJSON&type=code&l=JSON>

6) Для новых/непопулярных проектов можно делать так.
Сделать port-forward на сервис, скопировать все метрики(обычно по пути `/metrics`), вставить в любую нейронку, попросить нечто типа "*вот все метрики по %продуктнейм%, сделай мне общую графана борду, типовые сценарии использования, дальше поправлю сам*".

Бонус-инфа:
7) Необычный проект для синка clickops/IaC по бордам
- <https://github.com/grafana/grafana-git-sync-demo>
