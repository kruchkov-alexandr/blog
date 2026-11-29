---
title: "Тихо и незаметно вышла мажорная версия AWS Load Balancer Controller - 3.0.0"
date: 2026-02-03T06:04:52
lastmod: 2026-02-03T08:23:21
tags: ["kubernetes", "aws", "eks", "helm"]
telegram_id: 288
telegram_url: "https://t.me/makebreakreflect/288"
---

[\#kubernetes](../../../tags/kubernetes/) [\#aws](../../../tags/aws/) [\#eks](../../../tags/eks/) [\#helm](../../../tags/helm/)

Тихо и незаметно вышла мажорная версия AWS Load Balancer Controller - 3.0.0.
<https://github.com/kubernetes-sigs/aws-load-balancer-controller>
Вместе с ней и Helm-чарт тоже прыгнул на 3.x.
<https://github.com/aws/eks-charts/tree/master/stable/aws-load-balancer-controller>

Как я понял по заявлению мейнтейнеров, breaking changes в пользовательском API (Ingress, Service, Gateway) они не предполагают. 
Но issue на GitHub уже висят, так что посмотрим.
​
<u>Что важного и интересного (для меня):</u>
- Gateway API объявлен GA (production ready) - теперь можно смело использовать в бою, а не в тестовых проектах 🔥
​- Версия Helm-чарта выровнена с версией контроллера - раньше было 2.x контроллер с чартом 1.x, теперь 3.0.0 = 3.0.0. Наконец-то! ❤️
​- Новые фиксы NLB target groups, порядка сабнетов, AZ mismatch и webhook-сертификатов
​- CRD ListenerRuleConfiguration добавлен, но пока экспериментальный - не использовать в проде
- Минимальная версия Kubernetes - теперь официально требуется 1.24+ (интересно, кто ещё на таком старье сидит <span class="ce" data-ce="36894152b41f.webm">😁</span>)
​- IPv6 для internet-facing ALB/NLB - теперь нативно поддерживается без костылей, раньше были ограничения 🎉

<u>Нюансы с апгрейдом:</u>
- перед helm upgrade до 3.0.0 нужно вручную обновить CRD'ы. Issue #4555 прямо про это - люди натыкаются на проблемы, потому что в release notes это не очень явно прописано.
Но как по мне так это и очевидно, так как мы все знаем, что при хелм апгрейде​ CRD не обновляется никогда и ни у кого, архитектурная особенность самого хелма.
- для Gateway API нужны не только CRD самого контроллера, но и базовые Gateway API CRD (HTTPRoute, GatewayClass и т.д.), если их ещё нет в кластере

Сам, конечно же, я пока обновляться не буду.
Почитаю issues ещё недельку, потом с командой решим - стоит ли сразу или подождать патч-релиз.

Better safe than sorry, особенно с ингресс-контроллерами, которые держат весь трафик.

![](photo_120%4003-02-2026_06-04-52.jpg)
