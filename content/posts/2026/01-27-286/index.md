---
title: "Пока я спал там взломали все инторнеты и все кубернетисы"
date: 2026-01-27T09:51:23
lastmod: 2026-01-29T15:16:18
tags: ["kubernetes"]
telegram_id: 286
telegram_url: "https://t.me/makebreakreflect/286"
---

[\#kubernetes](../../../tags/kubernetes/)

Пока я спал там взломали все инторнеты и все кубернетисы.

Источник на английском с глубоким разбором.
- <https://grahamhelton.com/blog/nodes-proxy-rce>

Хорошие ребята, кого не жалко репостнуть:
- <https://t.me/tech_b0lt_Genona/6101>
- <https://labs.iximiuz.com/tutorials/nodes-proxy-rce-c9e436a9>

Хорошо, что все кубернетисы (кроме моих личных лабораторий) на предыдущих и нынешней работах это приватные сетки (что спасает от внешних негодяев, но не спасает от внутренних, но таких у нас нет).

Как проверить, подвержен ли ваш кластер/SA? А легко!
Копи-паст скрипта в своем кластере:

```shell
kubectl get serviceaccounts --all-namespaces -o json | \
jq -r '.items[] | "\(.metadata.namespace)\t\(.metadata.name)"' | \
while IFS=$'\t' read -r ns sa; do
  if kubectl auth can-i get nodes/proxy --as="system:serviceaccount:${ns}:${sa}" -n "$ns" >/dev/null 2>&1; then
    echo -e "${ns}\t${sa}\tyes"
  fi
done
```

Да, такие дела. Ну и порт 10250 должен быть доступен.
