---
title: "Синергия близко"
date: 2026-07-13T14:29:56
lastmod: 2026-07-13T14:33:29
tags: ["aws", "azure"]
telegram_id: 354
telegram_url: "https://t.me/makebreakreflect/354"
---

[\#aws](../../../tags/aws/) [\#azure](../../../tags/azure/)

Синергия близко.    
<span class="ce" data-ce="2e908455c87a.webp">☑️</span>»<span class="ce" data-ce="69e1780be1cd.webp">☁️</span>

<https://aws.amazon.com/about-aws/whats-new/2026/06/aws-security-hub-supports-monitoring-microsoft-azure/>

<u>AWS Security Hub теперь мониторит Azure. </u>
Не шутка, судя по всему.

Как я понял оно пока мониторит: Azure VMs, ACR-образы, Function Apps и Azure identities. 

SH сам находит эти ресурсы, гоняет их по CIS Benchmark, складывает в единый инвентори и подключает к существующим EventBridge-автоматизациям. 
То есть findings по AWS и Azure - <u>в одной консоли</u>, <u>в одном формате</u>!
Нечто невероятное как по мне.

Из минусов - не работает в ОАЭ <span class="ce" data-ce="f8f959737d09.webp">❔</span>, Бахрейне и Новой Зеландии, ну да не в первый раз с региональными огрызками сталкиваемся.

Так же у них появился новый функционал.
<https://aws.amazon.com/about-aws/whats-new/2026/07/aws-security-hub-network-scanning/>


Самое забавное тут не факт фичи, а то, что Амазон в принципе полез мониторить чужое облако. Обычно multi-cloud security продают Wiz, Orca и другие - потому что у самих вендоров конфликт интересов "з*ачем нам следить за конкурентом*". 
А тут AWS такой: <em>"сейчас наведём порядок и в вашем Ажуре всё будет в ажуре"</em>

Перекраивание рынка идёт уже сейчас. 
Прямо вот уже сейчас идёт. Выстоят только самые крепкие.

Ждём радости пользователей и горькие слёзки нескольких компаний в этой нише индустрии, куда лезет Амазон.
