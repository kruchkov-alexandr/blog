---
title: "№ 238"
date: 2025-11-16T17:53:06
lastmod: 2025-11-16T17:54:22
tags: ["kubernetes", "troubleshooting", "база"]
telegram_id: 238
telegram_url: "https://t.me/makebreakreflect/238"
---

[\#kubernetes](../../../tags/kubernetes/)  [\#troubleshooting](../../../tags/troubleshooting/) [\#база](../../../tags/%D0%B1%D0%B0%D0%B7%D0%B0/)

Так  какого рожна сломалось именно после обновления?
Вот тут самое вкусное.
Разработчики изменили не приложение, а `Dockerfile`<span class="ce" data-ce="0f591c09cfcf.webp">🤡</span>:

```docker
USER 1001
```

То есть теперь контейнер стартует не как root, а как 1001.
Но в `securityContext` при этом осталось:

```
fsGroup: 2000
runAsUser: 1001
runAsGroup: 1001
```


<u>fsGroup != runAsGroup</u> и kubelet пытается менять владельцев!!!
А tmpfs создаётся уже внутри контейнера процессом с UID 1001!!!

Получается конфликт:
- kubelet хочет chown
- контейнер уже что-то пишет
- tmpfs/emptyDir получаются с разными владельцами
И Kubernetes начинает жрать собственную ногу.

Ну и чо делать?
- Вариант 1: отключить fsGroup, если он реально не нужен

```
securityContext:
  runAsUser: 1001
  runAsGroup: 1001
  fsGroup: null
```

- Вариант 2: поставить fsGroup = runAsGroup

```
securityContext:
  runAsUser: 1001
  runAsGroup: 1001
  fsGroup: 1001
```

- Вариант 3: включить legacy режим

```
fsGroupChangePolicy: "Always"
```

<u>Предполагаю</u>, что третий вариант это костыль, пишу как вариант, но, я сделал вариант 2.
Но это не точно.

<u>Какие итоги:</u>
- снова нырнул в дебаггинг. Интересно, но снова потрачено время
- отмазкам "мы ничо не меняли" как обычно верить нельзя. Гит всё покажет
- я вообще не знаю как такое допускает архитектура куба, почему не сделать разумную валидацию где-то на это, ну бред же. Мы самолично стреляем себе в коленные чашечки и потом удивляемся "а чо не так то?"
