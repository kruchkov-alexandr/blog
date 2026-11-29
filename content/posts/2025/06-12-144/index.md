---
title: "Часть 1 из 2"
date: 2025-06-12T12:48:33
lastmod: 2025-06-12T13:35:16
tags: ["security", "git", "devops"]
telegram_id: 144
telegram_url: "https://t.me/makebreakreflect/144"
---

[\#security](../../../tags/security/) [\#git](../../../tags/git/) [\#devops](../../../tags/devops/)

<u>Часть 1 из 2.</u>

Рано или поздно все инженеры начинают расти профессионально.
Мы узнаем лучшие практики, оптимизируем существующий стек или инфру, внедряем новые технологии.
В какой-то момент мы даже следуем бест практис по security.
Добавление сканеров, проверки на бесящие всех CVE, пайплайны, pre-commit hooks  и selinux/securitycontext.
Перечислять всё не буду, это невероятно огромная область.

Но ~~интернет~~ git всё помнит. 
*Git is the source of truth*, как говорит мой коллега.
Это сейчас мы внедрили все практики и больше нет утечек паролей и токенов в гит, а храним всё в vault/aws sm/azure sa.
А что же в истории git?
В гите у нас могут остаться:
- токены
- private keys
- пароли

Давайте проверим и почистим за собой в репозитории.

Экспериментировать мы будем на публичных репах, чтобы вы сперва потренировались, ДО того, как будете ломать свои реальные репозитории<span class="ce" data-ce="b827b25d6e1a.webm">🤣</span>.

Предварительная подготовка
- установить `gitleaks` <https://github.com/gitleaks/gitleaks>
Эта штука позволяет <u>найти</u> секреты во всех ветках всех файлах всей гит истории.
Описание есть в ридми.
- устанавливаем `java`
- устанавливаем `bfg` <https://rtyley.github.io/bfg-repo-cleaner/>
я просто сделал так 

```shell
wget https://repo1.maven.org/maven2/com/madgag/bfg/1.14.0/bfg-1.14.0.jar
```

Эта штука помогает <u>удалить</u> лишнее найденное из гита.
- устанавливаем `jq` <https://github.com/jqlang/jq>
эта штука нам нужна для разового парсинга
- ну и `git`

Приступаем к поиску и очистке.
- форкаем себе рандом популярный проект, а почему бы и да
Ищём тут <https://github.com/trending?since=monthly>
есть какой-то `microsoft/qlib`
- клонируем себе форкнутый проект (у вас путь другой будет само собой)

```shell
git clone git@github.com:kruchkov-alexandr/qlib.git
```

- запускаем сканер утечки чувствительных данных не меняя директорию

```shell
>gitleaks detect --source qlib --log-opts="--all" --report-path findings.json

    ○
    │╲
    │ ○
    ○ ░
    ░    gitleaks

12:23PM INF 1790 commits scanned.
12:23PM INF scan completed in 696ms
12:23PM WRN leaks found: 1
```

Результатом будет джейсон файл с детальным описанием кто, когда, что и за тип секретов.
Можете открыть и посмотреть, что там утек 1 токен от разработчика(он может быть и реальным и фейком).
- Для удобства очищаем его от всего лишнего

```shell
cat findings.json | jq -r '.[].Secret' > passwords.txt
```

Для чего мы это делаем? 
Чтобы сгенерить и проверить содержимое файла passwords.txt и ЕСЛИ в нём есть то, чего НЕ НАДО удалять из гита и оно бы осталось в гите, надо убрать из этого файла. 
В этом файле то, что будет в последствии удалено из гита.
- заходим в гит репозиторий

```shell
cd qlib
```

- запускам `bfg`

```shell
>java -jar ../bfg-1.14.0.jar --replace-text ../passwords.txt
```

Видим длинную простыню текста, типа 

```
Commit Tree-Dirt History
------------------------
        Earliest                                              Latest
        |                                                          |
        .........................................................DDm
        D = dirty commits (file tree fixed)
        m = modified commits (commit message or parents changed)
        . = clean commits (no changes to file tree)

                                Before     After
        -------------------------------------------
        First modified commit | 21f0b394 | b3d34764
        Last dirty commit     | 63021018 | abf5a1bf
Changed files
-------------
        Filename   Before & After
        ---------------------------------------------------
        data.py  | 8de32f3f ⇒ 82298fe3, f6bd7809 ⇒ 8bd16038
In total, 159 object ids were changed. Full details are logged here:
        /home/***/GIT/INTERNET/qlib.bfg-report/2025-06-12/12-24-52
```

- ещё раз смотрим чего же мы там меняем(если есть хоть <u>любые</u> сомнения, прерывайте процесс! операция без бекапов не поддаётся восстановлению!!!)

```shell
cat /home/***/GIT/INTERNET/qlib.bfg-report/202*-0*-**/12-24-52/changed-files.txt
8de32f3f6c0373ca1b41fe6d3f4dbd4c23685d71 82298fe3811f0c36aa982a1ff23ee92289cc9346 data.py
f6bd780905649d8d004c13bd98a91044958b9573 8bd160386147b2007172e618dbe049b02cd4bcc3 data.py
```
