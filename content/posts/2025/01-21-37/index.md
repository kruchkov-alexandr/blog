---
title: "Мне уже двое написали про bottlerocket, так что не теряя времени, пока смелые…"
date: 2025-01-21T09:43:31
lastmod: 2025-01-21T11:19:18
tags: ["aws", "eks", "bottlerocket"]
telegram_id: 37
telegram_url: "https://t.me/makebreakreflect/37"
---

Мне уже двое написали про `bottlerocket`, так что не теряя времени, пока смелые духом не запустили это в прод, продолжу.

Немного теории:
В Kubernetes существует два типа эвикции (выселения) подов:
`Soft Eviction` (Мягкое выселение):
- Kubernetes сначала посылает сигнал SIGTERM поду, давая ему время корректно завершить работу
- Pod получает grace period (период отсрочки) для завершения работы
- По умолчанию grace period составляет 30 секунд
Можно настроить через параметр `--eviction-soft-grace-period` /`--eviction-soft`

`Hard Eviction` (Жёсткое выселение):
- Происходит немедленное удаление пода
- Pod получает сигнал SIGKILL
- Используется когда нужно срочно освободить ресурсы
Настраивается через параметр `--eviction-hard`

Основные триггеры эвикции:
- `memory.available`: доступная память
- `nodefs.available`: место на диске ноды
- `nodefs.inodesFree`: свободные иноды
- `imagefs.available`: место для образов контейнеров
Пороговые значения можно задавать как в процентах, так и в абсолютных величинах (например, 100Mi для памяти).

Дефолтные значения ванильного k8s можете посмотреть тут:
<https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/>
Для `AL2023` вот такие дефолт значения:

```
memory.available: "100Mi" 
nodefs.available: "10%" 
nodefs.inodesFree: "5%" 
imagefs.available: "15%"
```


❕Выше была общая теория, ниже практика.

[\#AWS](../../../tags/aws/) [\#EKS](../../../tags/eks/) [\#bottlerocket](../../../tags/bottlerocket/)
