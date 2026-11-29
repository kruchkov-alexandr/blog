---
title: "#251"
date: 2025-12-05T13:00:04
lastmod: 2025-12-10T21:44:38
tags: ["eks", "aks", "kubernetes"]
cover: "photo_108@05-12-2025_13-00-04.jpg"
telegram_id: 251
telegram_url: "https://t.me/makebreakreflect/251"
---

![](photo_108%4005-12-2025_13-00-04.jpg)

[\#eks](../../../tags/eks/) [\#aks](../../../tags/aks/) [\#kubernetes](../../../tags/kubernetes/) 

Апгрейд кластера кубернетис.
С чего начинать?

Начать сперва с проверки совместимости.
Время от времени некоторые ресурсы меняют версию API.
- что-то становится deprecated, например PSP
- что-то меняет версию с alpha, вырастая до v1
- что-то несёт с собой breaking changes

У AWS EKS есть собственные механизмы EKS Upgrade Insights/preflight‑checks, которые дают подсказки по deprecated API и аддонам прямо перед апгрейдом.
<https://aws.amazon.com/blogs/containers/accelerate-the-testing-and-verification-of-amazon-eks-upgrades-with-upgrade-insights/>

В OpenShift есть свои "pre‑update" проверки и рекомендации, но они более завязаны на платформу.
Значительная часть логики проверки касается операторов, etcd, сети и прочих специфичных для OpenShift компонентов.
<https://docs.redhat.com/en/documentation/openshift_container_platform/4.14/html/updating_clusters/preparing-to-update-a-cluster>

У Azure есть AKS Upgrade Readiness Check. AKS автоматически блокирует апгрейд, если обнаружены deprecated API. Так же проверяет не только deprecated API, но и всякие PDB, квоты, серты, IP адреса в сабнете​ и так далее.
<https://learn.microsoft.com/en-us/azure/aks/upgrade-cluster>

Это всё облачные куберы и их вендорлок решения.

Для bare-metal кластеров и для клауд куберов есть более универсальные решения:
- консольные утилиты для проверки всех сущностей куба (локально или в CICD):
- - <https://github.com/doitintl/kube-no-trouble>
- - <https://github.com/kubepug/kubepug>
- github action для CI/CD
- - <https://github.com/FairwindsOps/pluto>
- проверки аутдейт/депрекейтед helm чартов (<u>НЕ связана с API/апгрейд, опциональная проверка</u>)
- - <https://github.com/FairwindsOps/Nova>

Крайне важно понимать, что AKS проверяет deprecated API в течение 12 часов перед апгрейдом, а EKS использует 30-дневное окно, что важно для планирования процесса upgrade. То есть даже если вы исправили deprecated API, ошибка может оставаться в течении указанного времени. Планируйте заранее.

Всё эти проверки необходимо сделать **ДО** обновления кластера, иначе у вас будут весёлые часы после апгрейда.
