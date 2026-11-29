---
title: "Интересную штуку подглядел у коллеги"
date: 2025-11-12T14:35:17
lastmod: 2025-11-12T14:41:28
tags: ["terragrunt"]
telegram_id: 234
telegram_url: "https://t.me/makebreakreflect/234"
---

[\#terragrunt](../../../tags/terragrunt/)

Интересную штуку подглядел у коллеги.

```
provider "aws" {
...
  default_tags {
    tags = {
      environment     = "${local.environment}"
      managed_by      = "terragrunt"
      terragrunt_path = "${path_relative_to_include()}"  <<<<<< this one
    }
  }
}
```

Ну с тегами окружения и менеджед бай террагрант меня не удивить.
Но путь до модуля! Это гениально!
Гениально и <u>просто</u>.

Почему я раньше об этом не знал? Это ведь так удобно, сразу видно откуда чего куда и как.
В эпоху модулей из модулей, внутри которых модули из модулей, со [стаками](https://terragrunt.gruntwork.io/docs/features/stacks/), с композитными модулями - это чрезвычайно удобное мелкое дополнение.

*Наверняка это придумали в мезозое и уже успели заменить на что-то другое, а я узнал только сегодня, ну да и ладно* <em>🤡</em>
