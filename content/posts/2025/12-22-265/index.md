---
title: "Делаем бэкап параметр группы (привычка), потом выключаем в правильном порядке"
date: 2025-12-22T17:35:33
lastmod: 2025-12-22T17:43:52
tags: ["aws", "aurora", "rds", "troubleshooting"]
telegram_id: 265
telegram_url: "https://t.me/makebreakreflect/265"
---

[\#aws](../../../tags/aws/) [\#aurora](../../../tags/aurora/) [\#rds](../../../tags/rds/) [\#troubleshooting](../../../tags/troubleshooting/)

Делаем бэкап параметр группы (привычка), потом выключаем в правильном порядке:
Сначала проверяем, включён ли Enhanced Binlog:

```sql
SHOW VARIABLES LIKE 'aurora_enhanced_binlog';
```

Если 1 - значит, он был активен. 
Тогда выключаем его правильно:

Выключить Enhanced Binlog:

```
aurora_enhanced_binlog = 0
binlog_backup = 1 (возвращаем обычный бэкап)
```


Перезагружаем. Ждём перезагрузки.

Выключить сам binlog:

```
binlog_format = OFF
```

Ещё одна перезагрузка.

<u>Важно</u> (тут переуточнить в документации, если сами будете делать): 
В Aurora MySQL 3.x binlog\_backup = 0 используется только когда Enhanced Binlog включён. Если вы просто выставите binlog\_backup = 0 без aurora\_enhanced\_binlog = 1 - это неправильная конфигурация. Правильный порядок: сначала гасим Enhanced Binlog через aurora\_enhanced\_binlog = 0, потом уже можно вырубать binlog\_format = OFF.
​
Уже через 10-20 минут после перезапуска смотрим на графики.
А там у нас победа!!!!
Чо там чо там:
- `CommitLatency` снизился с 45ms до 12ms (99 перцентиль)
- `WriteThroughput` остался тем же, но WriteIOPS упал на 23%!!!!!!!! (только для этого проекта)
- `wait/io/redo_log_flus`h в Performance Schema перестал быть топ-1 контрибьютором latency
- Инсерты, которые раньше тормозили на 30-50ms, теперь выполняются за 8-15ms

Профиты повсюду:
- Команда разработки радуется.
- Мониторинг перестал краснеть.
- Яблоки вторым урожаем пошли.
- AWS Bill на IOPS снизился на $??? в месяц (не осталось в записях точная сумма).

<u>Итоги:</u>
<em>- Всегда аудируйте binlog.</em>
Даже если вы думаете, что он выключен - проверьте. SHOW VARIABLES LIKE 'log\_bin' - ваш лучший друг.
В Aurora MySQL 3.x по дефолту Enhanced Binlog выключен, но могут остаться включёнными legacy-настройки.
<em>- CDC - это не навсегда.</em>
Когда выключаете Debezium, DMS или любой другой CDC инструмент - проверьте, что выключили всё.
Включая aurora\_enhanced\_binlog.
Особенно на Aurora, где Enhanced Binlog не нужен для internal репликации.
<em>- синхронный binlog на write-heavy workload - убийца performance.</em> 
sync\_binlog = 1 + инсерты = гарантированная latency.
Если вам не нужен binlog - выключайте через правильную последовательность: сначала aurora\_enhanced\_binlog = 0, потом binlog\_format = OFF.
Если нужен - используйте Enhanced Binlog, он асинхронный и влияет на производительность меньше.
<em>- документируйте зависимости</em>
Если три года назад кто-то включил binlog для CDC - должна быть документация.
Если её нет - придётся расследовать, как детектив.
Используйте aws rds describe-db-parameters для аудита.
<em>- не бойтесь выключать то, что не используете.</em>
База не обидится. Зато станет быстрее.
Но делайте это в правильном порядке и в maintenance window.
<span class="spoiler">- наймите уже DBA-шника, хватит мучать девопсов </span><span class="spoiler">😀</span>
