---
title: "У bottlerocket нет дефолтных значений"
date: 2025-01-21T09:43:47
lastmod: 2025-01-21T09:46:31
tags: ["aws", "eks", "bottlerocket"]
telegram_id: 38
telegram_url: "https://t.me/makebreakreflect/38"
---

У `bottlerocket` нет дефолтных значений.
Вы это можете проверить командой на ноде

```shell
apiclient -u /settings | jq
```

Ну или же посмотреть в конфиге:
<https://github.com/bottlerocket-os/bottlerocket/blob/1.20.x/packages/kubernetes-1.29/kubelet-kubeconfig>
Там пусто.

Что же это значит?
Это значит, что по дефолту если у вас:
- под(ы) с эфемерным хранилищем сожрёт все место на ноде
- под(ы)  без лимитов цпу сожрёт всё процессорное время на ноде
- под(ы) без лимитов памяти сожрёт всю память на ноде
- диск заполнится имаджами под(а/ов) и гарбадж коллектор не успеет отработать
Ваша нода умрёт. Системные компоненты перестанут работать, кублету не хватит памяти и нода умрёт.
Нода не защищена от неконтролируемых действий со стороны подов.

Давайте это исправим:
- создадим темплейт/конфиг `bottlerocket.tpl` в нашем репозитории
- внутри добавим нечто типа такого

```toml
[settings.kubernetes]
api-server = "${endpoint}"
cluster-certificate = "${cluster_auth_base64}"
cluster-name = "${cluster_name}"
pod-pids-limit = 1024
image-gc-high-threshold-percent = 85
image-gc-low-threshold-percent = 80
container-log-max-files = 50
container-log-max-size = "100Mi"
[settings.kubernetes.system-reserved]
cpu = "200m"
ephemeral-storage = "1Gi"
memory = "1Gi"
[settings.kubernetes.kube-reserved]
memory = "893Mi"
[settings.kernel]
lockdown = "integrity"
[settings.host-containers.admin]
enabled = ${enable_admin_container}
[settings.host-containers.control]
enabled = ${enable_control_container}
[settings.kubernetes.eviction-hard]
"memory.available" = "1Gi"
"nodefs.available" = "20%"
"nodefs.inodesFree" = "5%"
"imagefs.available" = "15%"
[settings.kubernetes.eviction-soft]
"memory.available" = "10%"
[settings.kubernetes.eviction-soft-grace-period]
"memory.available" = "30s"
```

- добавить этот конфиг через юзердату

```hcl
resource "aws_launch_template" "node-launch-template" {
...
  user_data = base64encode(templatefile("${path.module}/../../templates/bottlerocket.tpl",
    {
      "cluster_name"             = aws_eks_cluster.eks.name #обязательный параметр!!!
      "endpoint"                 = aws_eks_cluster.eks.endpoint #обязательный параметр!!!
      "cluster_auth_base64"      = aws_eks_cluster.eks.certificate_authority[0].data #обязательный параметр!!!
      "aws_region"               = var.AWS_DEFAULT_REGION #обязательный параметр!!!
      "enable_admin_container"   = false
      "enable_control_container" = true
    }
  ))
}
```


Не буду описывать все параметры, они описаны тут:
<https://bottlerocket.dev/en/os/1.20.x/api/settings/kubernetes/#eviction-hard>
<https://github.com/bottlerocket-os/bottlerocket/blob/develop/README.md#description-of-settings>
Цифры можете брать из <u>дефолта</u>(выше писал), в моём примере цифры ровно под те требования, которые есть у меня в моим кластерам и приложениям. Не обязательно использовать все параметры, что есть в моём примере, можете только 4 параметра использовать.

<em>\* если вы хотите выдать доступ к вашим нодам, то в моем конфиге надо false поменять на true и дальше по инструкции</em>
<https://github.com/bottlerocket-os/bottlerocket?tab=readme-ov-file#control-container>

[\#AWS](../../../tags/aws/) [\#EKS](../../../tags/eks/) [\#bottlerocket](../../../tags/bottlerocket/)
