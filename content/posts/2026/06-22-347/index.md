---
title: "#347"
date: 2026-06-22T18:18:01
lastmod: 2026-06-22T18:19:49
tags: ["aws", "til"]
cover: "photo_150@22-06-2026_18-18-01.jpg"
telegram_id: 347
telegram_url: "https://t.me/makebreakreflect/347"
---

![](photo_150%4022-06-2026_18-18-01.jpg)

[\#aws](../../../tags/aws/) [\#TIL](../../../tags/til/)

Век живи, век учись.
Сегодня на работе узнал об ещё одном ограничении Амазона.
Всегда знал, что их много, но каждый раз как новый.

При попытке обновить инлайн полиси у роли "<em>всё поломалося!</em>" с текстом ошибки

```
Maximum policy size of 10240 bytes exceeded for role RoleName
```

И старая *уже* не работает и новую *ещё* не залить.<span class="ce" data-ce="0f591c09cfcf.webp">🤡</span>
Встало ракообразно.

Из забавного (иначе я не могу назвать):
- это именно <u>инлайн</u> полиси на IAM Role, а <u>не managed</u> полиси
- лимит на <u>суммарный</u> размер всех инлайн политик роли, а не только одной <span class="ce" data-ce="2b82b0b23a63.webm">😬</span>

Ну штош, придется оптимизировать, а как ещё.
Либо резать джейсон, либо выносить правила в менеджед полиси.

- <https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html>
