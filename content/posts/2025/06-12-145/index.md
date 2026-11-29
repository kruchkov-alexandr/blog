---
title: "Часть 2 из 2"
date: 2025-06-12T12:49:27
lastmod: 2025-06-12T12:54:00
tags: ["security", "git", "devops"]
telegram_id: 145
telegram_url: "https://t.me/makebreakreflect/145"
---

[\#security](../../../tags/security/) [\#git](../../../tags/git/) [\#devops](../../../tags/devops/)

<u>Часть 2 из 2.</u>

- теперь мы выдыхаем, принимаем решение и чистим

```shell
git reflog expire --expire=now --all && git gc --prune=now --aggressive
```

Это мы почистили ЛОКАЛЬНО гит, пока на ремоут сервер не заливали.
- проверяем, что локально всё чисто

```shell
cd ..
>gitleaks detect --source qlib --log-opts="--all" --report-path findings.json

    ○
    │╲
    │ ○
    ○ ░
    ░    gitleaks

12:29PM INF 1790 commits scanned.
12:29PM INF scan completed in 722ms
12:29PM INF no leaks found
```

То есть проверка показала, что все токены и пароли были удалены.
- крестимся и пушим в ремоут

```shell
cd qlib
git push origin --force
```

Всё, история в нашем форке почищена.
Можно ещё раз проверить всё
- удаляем локальный репозиторий

```shell
cd ..
sudo rm -r qlib
```

- клонируем с ремоута

```shell
git clone git@github.com:kruchkov-alexandr/qlib.git
```

- проверяем на утечки

```shell
gitleaks detect --source qlib --log-opts="--all" --report-path findings.json

    ○
    │╲
    │ ○
    ○ ░
    ░    gitleaks

12:33PM INF 1790 commits scanned.
12:33PM INF scan completed in 731ms
12:33PM INF no leaks found
```

- радуемся, что даже в истории гита нет утечек

Инструкция написана максимально подробно, чтобы те, кто подобного раньше никогда не делали, не допустили бы глупых ошибок. Сперва потренируйтесь на паблик репозиториях, отточите все действия до полного понимания и только потом надо чистить реальные репозитории на работе.
На реальных боевых репозиториях в идеале сделать бекап, прям gzip файлом, до всех изменений, если опыта мало и только потом приступать.

Инструкция длинная, кажется сложно, но на самом деле это лишь 5 команд и всё. 
Не бойтесь. Вы - инженер.
