---
title: "#160"
date: 2025-07-12T15:19:11
lastmod: 2025-07-12T15:23:00
tags: ["helm", "devops"]
cover: "photo_77@12-07-2025_15-19-11.jpg"
telegram_id: 160
telegram_url: "https://t.me/makebreakreflect/160"
---

![](photo_77%4012-07-2025_15-19-11.jpg)

[\#helm](../../../tags/helm/) [\#devops](../../../tags/devops/)

Валидации, проверки, линтеры.
Как много мы о них говорим, но и как это иногда важно.

У меня есть helm chart.
После изменения любых параметров или темплейтов я его проверяю.
- unit tests (ооооооочень редко и не всем нужно)

```shell
helm unittest ./helm-chart
```

- linter

```
helm lint helm-chart
```

Дальше публикация и куда-то релиз.

```
helm package helm-chart
```


Чарт готов, чарт проверен в пайплайне и пре-коммит хуками.

А что с values файлами на стороне приложений?
У меня же есть прекрасные коллеги с ровными руками.
Они могут в values файлах своих репозиториев при использовании нашего общего чарта допустить ошибку.
Ну так бывает, все ошибаются.
Могут написать "true" вместо true, могут не там сделать indent или вообще половину indent(1/3).
Которые при любых проблемах обвиняют девопсов <span class="ce" data-ce="242eb9397e2c.json">😮</span><span class="ce" data-ce="51dd2c0bbf7c.json">🫵</span><span class="ce" data-ce="bafdd61356ad.json">😮</span>.
Как быть тут?

На помощь мне приходит `schema validation`.
То есть на базе template мы генерируем schema.yaml файл, по которому будет идти сравнение values.yaml файлов у коллег.

Для начала я потренируюсь на кошках и возьму классный чарт отличного продукта
<https://github.com/cloudnative-pg/charts>
Клонирую его себе

```shell
git clone git@github.com:cloudnative-pg/charts.git
```


Затем мне надо написать схему.
Буду ли я просить нейронки? 
<span class="ce" data-ce="a6acc2e644c9.webm">👎</span>Да пошли они в хер, с ними голова вообще перестала работать.<span class="ce" data-ce="61bd70b3542a.webm">🐒</span>
Буду ли я сам писать схему? 
Да щас <span class="ce" data-ce="b827b25d6e1a.webm">🤣</span>.

Иду в awesome helm репу, ищу есть ли чего у нас там для скима валидейшн.
<https://github.com/cdwv/awesome-helm> 
Нахожу поиском там генератор (второй депрекейтед)
<https://github.com/dadav/helm-schema>
Читаю - всё ок, отлично подходит под мою задачу.
Качаю, распаковываю и так далее

```shell
wget https://github.com/dadav/helm-schema/releases/download/0.18.1/helm-schema_0.18.1_Linux_x86_64.tar.gz
tar -xvf helm-schema_0.18.1_Linux_x86_64.tar.gz
chmod +x helm-schema
sudo cp helm-schema /usr/local/bin/
```


Теперь иду в свой склонированный cnpg репозиторий

```
cd ~/GIT/INTERNET/cnpg/  #(у вас путь другой будет само собой)
```

и просто запускаю бинарь

```
helm-schema
```

Результатом будет json файл(ы) в каждом чарте.
Один из файлов выглядит так
<https://gist.github.com/kruchkov-alexandr/dc4cf3e4ac9af5719fb435d42e1873e6>

Чарт есть, генератор схема валидейшн есть, схема есть.
Осталось научиться проверять.

У меня есть три основных варианта использования схемы:
- подсунуть комментарии-аннотации в values.yaml 
- в VSCode мышкой клацнуть на схему и сам vscode будет подсвечивать ошибки
- команда в терминале в CICD

Мне больше нравится последний вариант автоматизации.
Немного душноты:
- команда `helm template` генерирует(рендерит) YAML манифесты.
- если есть файл `JSON` со схемой, то `helm template` проверяет ещё и схему!
