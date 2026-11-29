---
title: "№ 205"
date: 2025-09-17T13:51:24
lastmod: 2025-09-17T13:54:06
tags: ["aws", "eks", "kubernetes", "bottlerocket", "troubleshooting"]
telegram_id: 205
telegram_url: "https://t.me/makebreakreflect/205"
---

[\#aws](../../../tags/aws/) [\#eks](../../../tags/eks/) [\#kubernetes](../../../tags/kubernetes/) [\#bottlerocket](../../../tags/bottlerocket/) [\#troubleshooting](../../../tags/troubleshooting/) 

<u>Case: </u>
AWS EKS, Bottlerocket AMI. Случайно уронили коллектор логов, сбора не было несколько часов, но логи нужны прям сейчас. Если коллектор починить, то ждать долго(кстати какого фига долго я хз). 
Нужных логов в поде нет, в ArgoCD их тоже нет(логично же).
Как быть?

Можно слить с EKS node(s), но этот путь не очевидный, ведь у нас `Bottlerocket`.

Для начала нужно быть уверен, что вы включали админ доступ в TOML конфиге.`*`

```
# Доступ к системным логам, получению root-оболочки (sheltie), запуску journalctl, logdog и пр.
[settings.host-containers.admin]
enabled = true

# Доступ к Bottlerocket API для настроек и диагностики, но без глубокого доступа к логам и файловой системе ноды.
[settings.host-containers.control]
enabled = true
```

Ок, админ доступ включён.
Смотрим на какой ноде запущен наш под.

```shell
kubectl get pods -o wide | grep podname
...  ip-10-1-114-226.ec2.internal ...
```

Узнаем айди инстанса.

```shell
kubectl get node -o yaml ip-10-1-114-226.ec2.internal | grep -A4 -i "nodeid"
... "i-09cd72826bee50209" ...
```

Подключаемся к инстансу через SSM

```shell
aws ssm start-session --target i-09cd72826bee50209
```

Сейчас нет никаких прав, переходим в админа.

```
enter-admin-container
```

Ок, мы стали админами(через контейнер), теперь нам нужен шелл - шелти.

```
[root@admin]# sudo sheltie
```

Дальше просто смотрим в `/var/log/`

```shell
ls /var/log/containers/
argo-cd-argocd-application-controller-0_argo-cd_application-controller-dfb4d12f601e71ac373b30bfaad8d02b56141218e7bcc5f1358f3a7d8f7df7f7.log
...
```

Ну и смотрим логи

```shell
cat argo-cd-argocd-application-controller-0_argo-cd_application-controller-dfb4d12f601e71ac373b30bfaad8d02b56141218e7bcc5f1358f3a7d8f7df7f7.log
```


<em>"но Алекс, нам нужны все логи, как их слить к себе локально?"</em>
Ок, запускаем сборку логов в шелти

```
bash-5.1# logdog
```

После коллекции у нас логи хранятся на ноде в 

```
logs are at: /var/log/support/bottlerocket-logs.tar.gz
```

Теперь со своей локальной машины дёргаем их к себе через k8s API (да-да, я тоже не знал)

```shell
kubectl get --raw "/api/v1/nodes/ip-10-1-114-226.ec2.internal/proxy/logs/support/bottlerocket-logs.tar.gz" > ./bottlerocket-logs.tar.gz
```

У нас локально теперь все логи в `bottlerocket-logs.tar.gz`
Задача решена.`**`


`*` Если изначально админ доступ не включён, то всё не ок. По идее если его включаешь в момент задачи, то ноды пересоздаются и старые логи с нод исчезают в пучине небытия и бездны. Тогда уж лучше ждать окончания работы починенного коллектора логов.

`**` При необходимости повторить для других нод, если исторически старый под был запущен на других нодах.
