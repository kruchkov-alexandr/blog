---
title: "Сижу, разбираюсь с Crossplane и провайдерами для Azure"
date: 2026-01-20T19:01:55
lastmod: 2026-01-20T19:03:28
tags: ["kubernetes", "мысли"]
telegram_id: 281
telegram_url: "https://t.me/makebreakreflect/281"
---

[\#kubernetes](../../../tags/kubernetes/) [\#мысли](../../../tags/%D0%BC%D1%8B%D1%81%D0%BB%D0%B8/)

Сижу, разбираюсь с `Crossplane` и провайдерами для Azure.
- <https://docs.crossplane.io/latest/>
- <https://marketplace.upbound.io/providers> (да, мне понравились **upbound**)
Надо было кое-что найти, а обычный лист выдаёт сотни ответов без грепа.
Глянул сколько у нас всего кастом кайндов, а там..

Ах этот безумный-безумный мир.

```shell
kubectl api-resources --verbs=list | grep -v customresourcedefinition | wc -l
```

513

```shell
kubectl get crd -o name | wc -l
```

498

В наших кластерах CRD станет скоро больше, чем базовых сущностей кубернетиса.
Безумие, абсолютное безумие.

В целом можно на собеседовании/в баре с коллегами по девопс-цеху меряться:
<em>- У нас в кластере 498 CRD, а сколько у вас?</em>  <em>😁</em>

Скоро это будет показывать насколько зрелый проект, мощная команда и глубокое погружение в экосистему кубера <span class="spoiler">(надеюсь нет).</span>

Очередной раз не завидую всем молодым специалистам, кому надо будет учить этот кубер.
