---
title: "Иногда я сам горю от своей тупости детских ошибок"
date: 2025-03-03T19:22:13
lastmod: 2025-03-05T12:47:04
tags: ["trino", "grafana"]
telegram_id: 76
telegram_url: "https://t.me/makebreakreflect/76"
---

Иногда я сам горю от своей тупости детских ошибок.

Ну как вообще так можно было сделать?
Пилил дашборд графаны, в котором помимо привычных данных(CPU usage, memory, workers, queries etc) отображается ещё и данные напрямую из trino.
Прям внутри графаны SQL запрос.

```sql
SELECT
  date_format(started, '%H:%i:%s') as time,
  date_diff('second', started, last_heartbeat) as duration_seconds,
  state,
  query
FROM system.runtime.queries
WHERE (state = 'RUNNING' AND date_diff('second', started, last_heartbeat) > 10)
  OR (state = 'FINISHED' AND date_diff('second', started, last_heartbeat) > 10)
ORDER BY duration_seconds DESC
LIMIT 15
```

И он строит таблицу с временем, длительности запросов, статусом и квери(обрезано на скрине).
Таким образом можно отслеживать подвисшие запросы или неоптимизированные (например join 1000\*1000\*1000 от мастеров fatality-гениалити).
Потом это трансформирую графаной и вывожу.
Получил алерт - побежал в графану - увидел детальную инфу.

Как можно допускать такие ошибки?
Что такое 1.83 минуты?  Что такое 2.95 минут?
Как это интерпретировать?
Стыдоба, инженер-олень🤦‍♂️.

[\#trino](../../../tags/trino/) [\#grafana](../../../tags/grafana/)

![](photo_31%4003-03-2025_19-22-13.jpg)

![](photo_32%4003-03-2025_19-22-13.jpg)
