---
title: "Когда есть частая задача быстро смотреть содержимое секретов кубера, например…"
date: 2025-01-29T14:25:43
lastmod: 2025-11-10T18:41:21
tags: ["devops"]
telegram_id: 52
telegram_url: "https://t.me/makebreakreflect/52"
---

[\#devops](../../../tags/devops/)

Когда есть частая задача быстро смотреть содержимое секретов кубера, например пароли:

`~/.bashrc` (или любой другой шелл)

```shell
function kvs() {
    kubectl get secret "$1" -o json | jq '.data | map_values(@base64d)'
}
```


Пример использования:

```json
> kvs grafana-monitoring

{
  "admin-password": "pupupu",
  "admin-user": "pupupu@pupupu.ded",
  "ldap-toml": ""
}
```


<u>Особенности:</u>
- для тех, кто не любит тяжёлые плагины с kubectl или k9s
- эта функция-пример не учитывает неймспейс, но я всегда юзаю `kubens` и свичусь всегда, так что для меня ок

<em>\*kvs - kube view secret</em>
