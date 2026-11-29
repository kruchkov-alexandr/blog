---
title: "#170"
date: 2025-07-29T12:32:54
lastmod: 2025-07-29T13:51:15
cover: "photo_81@29-07-2025_12-32-54.jpg"
telegram_id: 170
telegram_url: "https://t.me/makebreakreflect/170"
---

![](photo_81%4029-07-2025_12-32-54.jpg)

Как узнать есть ли у тебя новая таска?

- прочитать в новостях <https://github.com/bitnami/charts/issues/35164>

- похихикать над картиночками <https://t.me/devops_untraveled/1879>

- нахмурить брови и проверить у себя на проде

```shell
kubectl get pods --all-namespaces -o jsonpath='{range .items[*]}{.metadata.namespace}{"\t"}{.metadata.name}{"\t"}{.spec.containers[*].image}{"\n"}{end}' | grep bitnami | wc -l

36
```

ну или точнее таргеты

```shell
kubectl get deployment,statefulset,daemonset,job,cronjob --all-namespaces -o jsonpath='{range .items[*]}{.metadata.namespace}{"\t"}{.metadata.name}{"\t"}{.kind}{"\t"}{.spec.template.spec.containers[*].image}{"\n"}{end}' | grep bitnami
```


- осознать, что часть напрямую чарты, а часть просто депенденси (Redis<span class="ce" data-ce="61bd70b3542a.webm">🐒</span>) и теперь предстоит масса работы

- сказать "штош" и пойти дальше это перепиливать, ну а чё делать ещё
