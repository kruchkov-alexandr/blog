---
title: "№ 209"
date: 2025-09-23T18:44:51
lastmod: 2025-09-23T23:04:49
tags: ["troubleshooting", "aws", "ssh", "retool", "paranoia", "linux"]
telegram_id: 209
telegram_url: "https://t.me/makebreakreflect/209"
---

[\#troubleshooting](../../../tags/troubleshooting/) [\#aws](../../../tags/aws/) [\#ssh](../../../tags/ssh/) [\#retool](../../../tags/retool/) [\#paranoia](../../../tags/paranoia/) [\#linux](../../../tags/linux/)

Ок, что же говорит ошибка. Текст типа

```
Test connection failed (120.327s):(SSH) Channel open failure: open failed
{query: "Connect Request", error: Object}
query: "Connect Request"
error: Object
message: "(SSH) Channel open failure: open failed"
data: Object
reason: 1
name: "Error"
message: "(SSH) Channel open failure: open failed"
```

и дальше огромная простыня трейса.
А ничего она не говорит, и так понятно, ясно понятно, нет подключения.
Прохожу снова по инструкции - всё ок.
Проверяю не менялся ли паблик ключ? Не менялся.
Не менялся ли пул публичных адресов? Не менялся.
Блин, ну я же не дурак.
Добавляю руками свой IP на секьюрити группу, подключаюсь на бастион хост и оттуда делаю телнет и подключение через cli к PostgreSQL.
Сетевая связность есть, коннект.
Проверяю ещё раз все секьюрити группы, поиск по коммитам, всё отлично.
Так, стоп, а предыдущие то ресурсы работают?
Захожу в `retool`, в давно созданные ресурсы - тест проходит ок.
 
Чешу репу, гуглю решения, закидываю в 3 нейронки - решения нет.
Общие предположения, да и только.
В общем в траблшутинге и логах я просидел долго. 
Чтобы не было стыдно, не буду говорить сколько, но много.

В итоге я просто начал смотреть все журналы, все конфиги и даже трейсы, мне было очень интересно.
Очевидно же, что у меня что-то не так, иначе бы ранее добавленные ресурсы не работали.

Спустя время дошёл до конца файла `/etc/ssh/sshd_config` перебирая по одному все включённые параметры, а там.... а там парам-пам-пам!
А там **паранойя**, ну прям рили **паранойя**.

```shell
# bastion host 1.2.3.4

cat /etc/ssh/sshd_config |grep -v "^#"
...
Match User retool
  PermitTTY no
  AllowTcpForwarding yes
  PermitOpen mysql.amazonaws.com:3306 docdb.amazonaws.com:27017
  ForceCommand /bin/echo "Shell disabled!"
```

Я даже сам забыл про эту паранойю!

В общем добавляю очевидное

```
...
PermitOpen mysql.amazonaws.com:3306 docdb.amazonaws.com:27017 postgresql.amazonaws.com:5432
...
```

Перезапускаю 

```shell
sudo systemctl restart ssh
```

и *Voilà*! - коннект от `retool` есть.

Описываюсь ребятам, они подтверждают, закрываю задачу.

<u>Какая же мораль? Как обычно:</u>
- не думай, что остальные глупее тебя, если пишут ошибка есть - значит она есть!
- вспоминай о своих параноидальных привычках, прежде, чем тратить время
- держи конфиг sshd в IaC (`ansible` например), а не руками заполняй, баран. Поиском по iac я быстро увидел бы причину

<em>\* адреса endpoints к БД само собой должны быть полными и длинными, короткие URL лишь для примера</em>
