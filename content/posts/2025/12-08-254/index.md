---
title: "И снова Newrelic"
date: 2025-12-08T16:01:48
lastmod: 2025-12-09T18:36:45
tags: ["costoptimization", "newrelic"]
telegram_id: 254
telegram_url: "https://t.me/makebreakreflect/254"
---

[\#costoptimization](../../../tags/costoptimization/) [\#newrelic](../../../tags/newrelic/)

И снова Newrelic.
<em>"Алекс, у нас за последний год возрос биллинг за newrelic.
Можно ли как-то это оптимизировать?"</em>

"*Ну удалите его к херам*" - думаю я.
Но вслух говорю, конечно же - <em>"Да-да, конечно. ща-ща, сейчас гляну чего там, подождите, пожалуйста</em>".

Зашёл в админ панель, а там и правда по делу меня дёрнули - ведь прайс уже $4200+ в месяц

Вернёмся к базе:  за что чарджит newrelic?
- лицензии пользователей
<https://docs.newrelic.com/docs/accounts/accounts-billing/new-relic-one-user-management/user-type/>
- data ingestion
сколько трафика (любого) отправили от аппликешнов - за сколько и платим

Первым делом иду смотреть за что чарджит сейчас, скачиваем билл за последние 6 месяцев. 
<https://one.newrelic.com/admin-portal/plan-management/billing>

Да, всё так и есть, лицензии и трафик. 

Обговорил с боссами, урезал 4 из 10 юзеров. 
Этот пункт готов.

`Ingestion`. Из чего ты состоишь? 
<https://one.newrelic.com/admin-portal/data-ingestion/home?account=>
Top usage в данном случае это
- трейсы
- логирование 
- ивенты (транзакции)
- кастом ивенты (кастом транзакции)
Всё остальное ничтожно.

Хорошо, понятно, но какие именно приложения какой именно трафик генерят?
Насколько невероятно крутой интерфейс и удобство у самого newrelic для приложений и насколько он убогий для usage вещей. С ходу понять кто именно и за что сложно. 

На помощь мне приходит их встроенная в UI SQL консоль. 
- топ апп по трейсингу

```sql
SELECT bytecountestimate()/10e8 FROM `Span`, `SpanEvent` WHERE instrumentation.provider != 'pixie' FACET appName OR service.name OR entity.name LIMIT 15 SINCE unixtimestamp UNTIL unixtimestamp
```

- топ ивентов

```sql
SELECT bytecountestimate()/10e8 FROM `Transaction`, `TransactionError` FACET appName LIMIT 15 SINCE unixtimestamp UNTIL unixtimestamp
```

- топ метрик

```sql
SELECT bytecountestimate()/10e8 FROM `Metric` WHERE instrumentation.provider != 'kentik' AND instrumentation.provider != 'pixie' FACET CASES (WHERE newrelic.source = 'agent' AS 'Metric Time Slices', WHERE newrelic.source != 'agent' OR newrelic.source IS NULL AS 'Dimensional Metrics') SINCE unixtimestamp UNTIL unixtimestamp
```


Делаю несколько запросов за последние 30/60/90/180 дней сперва по типу трафика. 

Промежуточные итоги:
- апп1 пишет много трейсов
- апп2 и апп3 пишут много транзакций
- апп5 пишет много кастом ивентов
и так далее

В целом понятно, иду в документацию и утопаю в миллиарде информации.
Много терминологий, много названий, ничего не понятно, но очевидно одно:

> newrelic выезжает на дефолтах

<u>Дефолт значения высокие/включены по умолчанию</u> и надо это дело вырубать.

Дальше точечно прохожу по всем топам, в разных стеках разное решение.
- в php вырубаем в 10 раз меньше семплирование

```
newrelic.span_events.max_samples_stored       = 200   # was 2000
```

- в golang, например

```shell
NEW_RELIC_SPAN_EVENTS_MAX_SAMPLES_STORED=200  # was 1000 (default)
NEW_RELIC_TRANSACTION_EVENTS_MAX_SAMPLES_STORED=2000  # was 10000 (default)
NEW_RELIC_APPLICATION_LOGGING_FORWARDING_ENABLED=false # was true (default)
```

+ обновил агента, так как старая версия не умела работать с этими переменными
Для других стеков были другие решения, в заметках не сохранилось.

Что же я сделал? <u>Я уменьшил количество семплов в минуту.</u>

Давайте поясняю ещё раз:
<em>"Каждую минуту каждый POD каждого приложения отправляет условные 10000 ивентов (транзакций). Это количество ивентов нам не нужно, его слишком много и там по сути мусорная для нас дата. Она не нужна, её можно сократить. Если нам покажется, что её нехватает, но можно добавить. Снижение транзакций/трейсов в 5-10 раз дало снижение Ingestion в 5-10 раз</em>.

Из минусов: результат подобной работы виден не сразу, а лишь спустя 5-7 дней, на графиках и в NewRelic UI SQL.
