---
title: "№ 147"
date: 2025-06-16T18:45:34
lastmod: 2025-06-16T18:51:55
tags: ["docker", "troubleshooting", "одинденьизжизни"]
telegram_id: 147
telegram_url: "https://t.me/makebreakreflect/147"
---

[\#docker](../../../tags/docker/) [\#troubleshooting](../../../tags/troubleshooting/) [\#одинденьизжизни](../../../tags/%D0%BE%D0%B4%D0%B8%D0%BD%D0%B4%D0%B5%D0%BD%D1%8C%D0%B8%D0%B7%D0%B6%D0%B8%D0%B7%D0%BD%D0%B8/)

Иногда нам всем нужна <u>Лицензия на Убийство Костыль</u>.
Как в одном из [фильмов](https://en.wikipedia.org/wiki/Licence_to_Kill) про Бонда.

<u>Ситуация</u>: резко к вам прибегают и говорят "У НАС ПРОБЛЕЕЕМА".
Нырнув внутрь "проблемы", понимаю, что 19 из 20 <u>разных</u> микросервисов на <u>разных</u> стеках начали ругаться на один из веб-сайтов партнёров. Что-то не так с сертификатом.
Проверяем изнутри пода

```
> curl https://*******.com/
curl: (60) SSL certificate problem: unable to get local issuer certificate
More details here: https://curl.haxx.se/docs/sslcerts.html

curl failed to verify the legitimacy of the server and therefore could not
establish a secure connection to it. To learn more about this situation and
how to fix it, please visit the web page mentioned above.
```

Проверяю локально - всё ок с сайтом(он не наш).
Ладно.
~~Лезем в гугл~~ спрашиваем в чате девопс\_ру чего есть ныне для анализа SSL.
Дали рекомендацию - <https://www.ssllabs.com/>
Проверяю сайт - ранг B, в целом всё ок, но есть вопросики.
Они обновили новый серт, у нового серта новый УЦ(я так понял).

Созвон с коллегами, говорю так и так, сайт чужой, проблема с ним, у нас вроде всё ок.
Однако бизнес <u>не согласен со мной</u>(и, наверное, прав на 100%).
Говорят "<em>да, мы знаем, что проблема скорее всего не у нас. Да, мы поняли, что это надо им писать. Но у нас бизнес и денежки, Пока они(владельцы сайта-партнёра) отреагируют, у нас не ок работает НАШ бизнес.
А где НАШ бизнес - там проблема у нас. Возможно ли быстро решить нашими средствами эту проблему?</em>"
Чуток поэкспериментировал локально, за пять минут нашёл пару очевидных решений.
Спрашиваю лицензию на костыль, мне дают карт-бланш.

Ну ок, лицензия получена, пилим фиксы.
В одном имадже (где старые from имаджи)

```docker
FROM node:*****
...
# temporary fix for https://*****.com/
RUN wget https://sectigo.tbs-certificats.com/SectigoPublicServerAuthenticationRootR46.crt -O /usr/local/share/ca-certificates/sectigo-root.crt && update-ca-certificates
...
```

В другом имадже залепить, если ещё нет, и пересобрать 

```docker
...
RUN update-ca-certificates
... 
```

(показываю одним слоём, но вообще он был добавлен к один длинный run).
<span class="spoiler">Да, было добавление ca-certificates, но не было команды на апдейт </span><span class="spoiler">🐒</span>

И так далее.

Пересобираем, деплоим, проблема ушла.
Ура, бизнес ликует.

<u>Выводы:</u>
А кто тут виноват? Я не знаю.
Владелец сайта и новый УЦ?
Наши "устаревшие сервисы" со старым списком со старыми сертами?
Отсутствие регулярных пересборок имаджей и скачивание всех новых сертов?
Чёрт его знает.
