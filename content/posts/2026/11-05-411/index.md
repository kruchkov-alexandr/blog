---
title: "Прошу прощения за частый постинг, но это ор выше гор"
date: 2026-11-05T14:04:03
lastmod: 2026-11-05T19:12:42
tags: ["security", "всратость"]
telegram_id: 411
telegram_url: "https://t.me/makebreakreflect/411"
---

[\#security](../../../tags/security/) [\#всратость](../../../tags/%D0%B2%D1%81%D1%80%D0%B0%D1%82%D0%BE%D1%81%D1%82%D1%8C/)

Прошу прощения за частый постинг, но это ор выше гор.

<https://sshhole.com/>

Новая штука, теперь в OpenSSH на musl: Alpine, OpenWrt, Buildroot, Yocto.

На аккаунты, где пароля нет вообще, <u>пускает с любым паролем длиной от 257 до 1024 символов. </u>
Key-only юзеры, LDAP-юзеры и root на некоторых образах Alpine.

Как так?
Никто не накосячил по отдельности. Просто наслоилось за 14 лет:
- 2012: musl меняет crypt(), при ошибке теперь возвращает "\*", а не NULL
- у пароля лимит 256 байт
- 2016: OpenSSH добавляет fake-salt против перебора юзеров
- 2019–2022: Alpine меняет блокировку root

И "\*", который "никогда ни с чем не совпадёт", внезапно совпадает <span class="ce" data-ce="3ef3d115514b.webm">🤣</span><span class="ce" data-ce="3ef3d115514b.webm">🤣</span><span class="ce" data-ce="3ef3d115514b.webm">🤣</span><span class="ce" data-ce="3ef3d115514b.webm">🤣</span><span class="ce" data-ce="3ef3d115514b.webm">🤣</span>
