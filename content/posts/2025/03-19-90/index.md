---
title: "#90"
date: 2025-03-19T15:19:12
lastmod: 2025-03-19T15:35:01
tags: ["aws", "aurora", "terraform", "finops"]
cover: "photo_37@19-03-2025_15-19-12.jpg"
telegram_id: 90
telegram_url: "https://t.me/makebreakreflect/90"
---

![](photo_37%4019-03-2025_15-19-12.jpg)

![](photo_38%4019-03-2025_15-19-13.jpg)

![](photo_39%4019-03-2025_15-19-13.jpg)

[\#aws](../../../tags/aws/) [\#aurora](../../../tags/aurora/) [\#terraform](../../../tags/terraform/) [\#finops](../../../tags/finops/)
*Материал уровня senior*

Мы умеем определять тип инстанса - по нагрузке на CPU/Memory и другим факторам.
Но насколько эффективно мы выбрали  `Cluster storage configuration` Авроры вашего проекта?
Эффективно ли это спустя год или два?
А никто не знает, давайте разбираться.

- сперва пилим Dashboard к нашему существующему кластеру
<https://gist.github.com/kruchkov-alexandr/d9335d7927e58d06557b994dc9f194de>
- применяем, видим панель в CloudWatch
Сверху у нас панель чтения/записи хранилища, снизу размер базы данных (+снепшоты?).
Разделение нужно из-за разницы масштабов и удобства экспорта.
- выбираем период три месяца и кликаем на трех точках у обоих панелей и выбираем `Download as .csv` и качаем оба файла
- заходим в cost explorer и экспортируем дату за три месяца по кластеру
- заходим в вашу любимую AI(я спрашивал у клаудии, перплексити и грок3, все платные) и пилим промт нечто типа(*можете писать свой, если мой вам кажется тупым*):
"*Help me decide if we should switch to Amazon Aurora I/O-Optimized. Use the attached billing screenshot/csv, three-month IOPS data from the CSV, and the IOPS/storage graphs to analyze our costs. Calculate our current I/O expenses, compare them to I/O-Optimized costs and check if our I/O costs exceed AWS’s 25% threshold for switching. Look at IOPS and storage trends, then recommend whether to switch, including specific cost figures. I’ve attached all files (billing, CSV, graphs).
based on this article*
<https://aws.amazon.com/blogs/database/estimate-cost-savings-for-the-amazon-aurora-i-o-optimized-feature-using-amazon-cloudwatch/>"

- ждём ответа и все 4 нейронки мне выдали на 95% одинаковый подробнейший расчёт ответ. Вкратце "`Переходить пока рано`".
- пишем менеджеру/боссу
<em>I've analyzed our infrastructure costs over the last three months billing and IOPS data, to see if switching to Amazon Aurora I/O-Optimized makes sense. Right now, it's not cost-effective. Our I/O costs an average of $\*\*\*\*\*\*\* monthly (\*\*\*\*\*\*\*\*\*\*\*\* I/Os at $\*\*\*\* per million). Moving to I/O-Optimized would increase instance costs by \*\*\*%, from $\*\*\*\*\*\*\* to $\*\*\*\*\*\*\* - a $\*\*\*\*\*\*\* jump, which is $415.21 more than our current I/O expenses.
Our IOPS trends show peaks up to \*\*\* but no major growth, averaging ~\*\* Write and ~\*\*\*\* Read IOPS hourly in February. Storage usage is growing at \*\*\* GB/month, but that doesn't impact the I/O-Optimized cost comparison. AWS suggests I/O-Optimized when I/O costs exceed \*\*% of total Aurora spend, but ours ($\*\*\*\*\*\*) are only \*\*% of the $\*\*\*\*\*\*\* total, so we're below that threshold.
I recommend sticking with our standard configuration for now. We should keep monitoring I/O activity -if it exceeds \*\*\*\* I/Os monthly or I/O costs reach \*\*% of our Aurora spend, we can revisit I/O-Optimized.</em> 
Прикладываем все файлы,скрины,расчёты.
- закрываем таску и трекаем время

Всё вышеописанное заняло у меня минут 15, а вот подготовительные работы(чтение про фичу, особенности, лимиты, как считать, написание борды, особенности биллинга и тп) почти половину дня. 
\* Если не верите ИИ, можете пересчитать вручную<span class="ce" data-ce="61bd70b3542a.webm">🐒</span>

Дополнительные полезные ссылки(а вдруг вы мне не верите): 
- анонс фичи
<https://aws.amazon.com/about-aws/whats-new/2023/05/amazon-aurora-i-o-optimized/>
- обзор менеджер уровня
<https://aws.amazon.com/awstv/watch/b9bfc040ac5/>
- пример расчётов (там руками считают, без ИИ)
<https://aws.amazon.com/blogs/database/estimate-cost-savings-for-the-amazon-aurora-i-o-optimized-feature-using-amazon-cloudwatch/>
