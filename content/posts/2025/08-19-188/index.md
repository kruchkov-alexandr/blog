---
title: "История вторая. GitHub"
date: 2025-08-19T12:09:14
lastmod: 2025-08-22T23:12:48
tags: ["gitlab", "github", "secrets", "security"]
telegram_id: 188
telegram_url: "https://t.me/makebreakreflect/188"
---

[\#gitlab](../../../tags/gitlab/) [\#github](../../../tags/github/) [\#secrets](../../../tags/secrets/) [\#security](../../../tags/security/)

<em>История вторая. GitHub.</em>

Однажды мне надо было в моём личном репозитории кое-чего вывести в лог текстом. Ну буквально `echo "hello Barbie!"`
В логах же я увидел `"hello ***bie!"`
Не сразу понял, пришлось сделать несколько тестов. Оказалось, что GirtHub при совпадении ЛЮБОЙ части ЛЮБОГО доступного(это важно) секрета маскирует символы звёздочкой.
То есть если у нас есть какой-то секрет, внутри которого есть `"Bar"` то при попытке напечатать `Barbie` GitHub будет маскировать `Bar`.
Любопытство вязло вверх и я написал простой воркфлоу.

```
jobs:
...
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v4
        with:
          python-version: "3.x"
      - name: Run print_secret script
        run: python scripts/print_secret.py
        env:
          SUPERSECRET: ${{ secrets.AWS_ACCESS_KEY_ID }}
      - name: Upload found secret artifact
        uses: actions/upload-artifact@v4
        with:
          name: found-secret
          path: found_secret.txt
          if-no-files-found: error
```

Сам скрипт простой, как три копейки.
<https://gist.github.com/kruchkov-alexandr/241bb761b183800e2220c10878089214>
Что делает скрипт? Берёт на вход название секрета, печатает символы из чарсета, ожидает \* при совпадении часть секрета, идёт дальше.
В логе это выглядит буквально 

```shell
Run python scripts/print_secret.py
*???????????????????
**??????????????????
***?????????????????
****????????????????
*****???????????????
******??????????????
*******?????????????
********????????????
*********???????????
**********??????????
***********?????????
************????????
*************???????
**************??????
***************?????
****************????
*****************???
******************??
*******************?
********************
```

За 0.0001мс мы "расшифровываем" любой секрет. Просто заходим в артефакты, качаем файл и забираем значение секрета). Алгоритм простой, как три копейки - гитхаб нам сам показывает, какие и где символы он маскирует.
А количество звёздочек - длина секрета)

<span class="spoiler">На самом деле у GitHub работает и через base64, как в первой истории, но со скриптом мне было просто интересно повозиться </span><span class="spoiler">😀</span><span class="spoiler">
Прикольная же идея! </span>

Я зарепортил и это, отметив, что это работает на личных репозиториях и в репозиториях организации с сильно ограниченным доступом. То есть любой ваш коллега может расшифровать любой доступный ему секрет.

Получаю ответ:
*Thanks for your submission! As noted at* <https://developer.github.com/v3/actions/secrets/#create-or-update-a-secret-for-a-repository> <em>... "Anyone with write access to the repository can use this endpoint". It is intentional that write-access to a repository grants both read and write access to secrets. Naturally, write-access users can read all secrets. Likewise, write-access users are intended to be able to create/edit secrets because they should be able to edit/create workflows and would need to be able to configure secrets to do so. GitHub is aware that there may be some discrepancies between the API and what is apparently accessible from the web UI. GitHub is tracking several issues related to this feature and Actions generally. There may be modifications or more strict enforcement in the future, but we have nothing to announce at the moment.</em>

Записываем себе - <u>гитхаб не гарантирует ничего по сохранности секретов</u>(когда мы же сами даём права в репозиторию\*).
Никакой иронии - мне понятна позиция в целом.
