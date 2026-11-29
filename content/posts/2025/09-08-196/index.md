---
title: "Возможно кто-то из инженеров сейчас сидит и не может найти работу, потому что…"
date: 2025-09-08T12:35:03
lastmod: 2025-09-08T12:39:51
tags: ["ocr", "ats", "cv", "ai", "ascii", "pdf"]
telegram_id: 196
telegram_url: "https://t.me/makebreakreflect/196"
---

[\#ocr](../../../tags/ocr/) [\#ats](../../../tags/ats/) [\#cv](../../../tags/cv/) [\#ai](../../../tags/ai/) [\#ASCII](../../../tags/ascii/) [\#PDF](../../../tags/pdf/)

Возможно кто-то из инженеров сейчас сидит и не может найти работу, потому что его CV в PDF файле не могут <u>распарсить</u> AI боты и ATS. Банальный баг и невнимательность.

Внезапно узнал, что если вы, как и я, создаёте шаблон CV в MS Word, а потом сохраняете как PDF, то есть бага.

Word -\> <u>print</u> as PDF = ❌ non-ASCII characters
Word -\> <u>save</u> as PDF = ✅ всё ок (кроме сраных длинных типографских тире)

С печатью в PDF, например, вместо сочетания `TI/ti` будет <u>спецсимвол</u>.

```
documenta�on, suppor�ng, GitHub Ac�ons
```

Ровно как и все типы минусов/дефис/тире (их вроде около 5-6 типов).

Быстро советы:
- НЕ используйте печать как PDF для сохранения документа
- сделал PDF(любым способом) - открыл PDF - выделил всё ctrl+A - скопировал ctrl+c - вставил на странице <https://pages.cs.wisc.edu/~markm/ascii.html> - и так до тех пор, пока не будет спецсимволов.

Сейчас всё обрабатывают роботы при первичном скрининге.
Дайте роботам шанс дотащить ваш CV хотя бы до HR, сделайте его читаемым.❤️

Ссылки на почитать(опционально):
- <https://pages.cs.wisc.edu/~markm/ascii.html>
- <https://my.onu.edu/sites/default/files/applicant_tracking_system_resume_guide.pdf>
- <https://careerservices.uic.edu/wp-content/uploads/sites/26/2017/08/Ensure-Your-Resume-Is-Read-ATS.pdf>
- <https://drive.google.com/file/d/1X5pOmi-s_ZIKPkKsVVElWhSjv80ihyS5/view>
