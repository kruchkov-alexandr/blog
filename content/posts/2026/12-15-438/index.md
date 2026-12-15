---
title: "#438"
date: 2026-12-15T13:00:00+01:00
tags: ["aws", "kubernetes", "security"]
cover: "438_AQADryNrGzgkAUl-.jpg"
telegram_id: 438
telegram_url: "https://t.me/makebreakreflect/438"
---

![](438_AQADryNrGzgkAUl-.jpg)

[\#aws](../../../tags/aws/) [\#kubernetes](../../../tags/kubernetes/) [\#security](../../../tags/security/)

<em>- "Да чо там, Алекс, тут одна правка, минут за десять сделаешь!"</em>

- - - 
Спойлер-пояснение для тех, кто не работал с AWS EKS, и не понял этой *болезненной* шутки.

<span class="spoiler">При hop limit 2 любой под в кластере может стащить креды роли ноды, а прав у неё обычно, особенно в стартапах, как у бога. При 1 не может. Ну и дали задачу сделать секьюрнее.
</span><https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/launch_template><span class="spoiler">

Что </span><span class="spoiler">реально стояло за этой цифрой:
- перерыть CloudTrail в поисках тех, кто живёт на чужих кредах
- переселить их на IRSA. LB controller, как выяснилось, даже свой VPC узнавал через IMDS🌚
- выкатить на стейдж, потом на прод по одной node group, после каждой смотреть логи, Falco и CloudTrail
- пережить два отката одной группы: сначала у AWS кончились инстансы, потом один под полчаса не умирал, пока не доделает свою работу, и EKS сдался первым
- катить в 8 утра вместе с владельцами сервиса, чтобы никого не оборвать
- найти под конец 5 забытых node groups с той же двойкой
- всё равно сломать тестовое окружение </span><span class="ce" data-ce="8474c9908e69.webm">🤡</span><span class="spoiler">

1 GitLab MR для смены 2 на 1 и...
...17 MR чтобы предварительно устранить все косяки с правами и...
...три недели времени на всё, от вычитки сотен логов и аудита до конечного свичинга </span><span class="ce" data-ce="bd4f94ac447b.webm">😢</span>
