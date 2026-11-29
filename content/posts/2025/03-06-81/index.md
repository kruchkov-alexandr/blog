---
title: "2) \"как дебажить vmrule?\""
date: 2025-03-06T17:10:08
lastmod: 2025-03-06T17:22:49
tags: ["alertmanager"]
telegram_id: 81
telegram_url: "https://t.me/makebreakreflect/81"
---

2) <em>"как дебажить vmrule?"</em>
Например чтобы отправить собственную метрику для проверки каких-то кондишнов
- коннектимся к vmagent

```
>k port-forward svc/vmagent-tratata-prod-aks-us-1 8429
```

- отправляем придуманное событие в vmagent

```shell
curl -X POST http://localhost:8429/api/v1/import/prometheus \
-d 'kube_pod_status_phase{phase="Pending",exported_namespace="test-namespace",pod="logical-backup-pgsql-test-pod",cluster="test-prod-cluster"} 1'
```

- проверяем что этот алёрт ок в виктории метрикс, например нам важно какой северити у него стал/есть (этот кусок прям в Prometheus/VM/Grafana explore вводить)
 `ALERTS{alertname="KubernetesPodNotHealthy", pod="logical-backup-pgsql-test-pod"}`
- не забываем <u>потушить</u> алёрт, иначе он будет висеть <u>вечно</u>

```shell
curl -X POST http://localhost:8429/api/v1/import/prometheus \
-d 'kube_pod_status_phase{phase="Pending",exported_namespace="test-namespace",pod="logical-backup-pgsql-test-pod",cluster="test-prod-cluster"} 0'
```

Удаление нужно в том случае, когда вы <u>не</u> хотите, чтобы это попало в алёртменеджер. Вам же просто протестировать `vmrules`.
`❕vmalert` происходит ДО попадания в `alertmanager`.

3) <em>"как проверить рулесы алертменеджера"</em>
отправить курл запрос типа

```shell
curl -X POST https://alertmanager.domain.com/api/v1/alerts \
-H "Content-Type: application/json" \
-d '[
 {
   "labels": {
     "alertname": "KubernetesPodNotHealthy",
     "cluster": "test-prod-cluster",
     "exported_namespace": "test-namespace",
     "pod": "logical-backup-pgsql-test-pod",
     "phase": "Pending",
     "emoji": "🔥",
     "incident_type": "outage"
   },
   "annotations": {
     "summary": "POD'"'"'s state is `Pending` for `test-prod-cluster`/`test-namespace`/`logical-backup-pgsql-test-pod`",
     "description": "Pod test-namespace/logical-backup-pgsql-test-pod has been in a non-running state for longer than 15 minutes.\n  VALUE = 1\n  LABELS = map[cluster:test-prod-cluster exported_namespace:test-namespace phase:Pending pod:logical-backup-pgsql-test-pod]"
   },
   "startsAt": "'$(date -u +"%Y-%m-%dT%H:%M:%SZ")'",
   "endsAt": "'$(date -u -d "+3 minutes" +"%Y-%m-%dT%H:%M:%SZ")'"
 }
]'
```

[\#alertmanager](../../../tags/alertmanager/)
