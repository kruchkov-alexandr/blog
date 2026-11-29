---
title: "Совершенно ожидаемо и неожиданно одновременно Nvidia выпустила бесплатные…"
date: 2026-04-14T16:41:18
lastmod: 2026-04-14T16:49:48
tags: ["ai", "devops"]
telegram_id: 318
telegram_url: "https://t.me/makebreakreflect/318"
---

[\#ai](../../../tags/ai/) [\#devops](../../../tags/devops/) 

Совершенно ожидаемо и неожиданно одновременно Nvidia выпустила **бесплатные** эндпойнты к популярным LLM моделям.
<https://build.nvidia.com/models?filters=nimType%3Anim_type_preview&orderBy=weightPopular%3ADESC>

А давайте-ка глянем, так ли оно.

- прошел регистрацию (мой `gmail` аккаунт) ✅
- прошел верификацию (номер телефона <u>НЕ РФ</u>, другие страны не проверял само собой) ✅
- выбрал рандомную модель 
<https://build.nvidia.com/moonshotai/kimi-k2-instruct>
- нажал `view code `
- нажал в окошке `generate API key`
- скопировал код к себе локально в файл `1.py` , добавил context простой вопрос про `хокку`

```python
from openai import OpenAI

client = OpenAI(
  base_url = "https://integrate.api.nvidia.com/v1",
  api_key = "nvapi-m3_bqO98rY-а-зачем-вам-мой-токен-BAMIGI-tLbz3VQ20MpwyTbU-"
)

completion = client.chat.completions.create(
  model="moonshotai/kimi-k2-instruct",
  messages=[{"role":"user","content":"Write a haiku about infrastructure as code."}],
  temperature=0.6,
  top_p=0.9,
  max_tokens=4096,
  stream=True
)

for chunk in completion:
  if not getattr(chunk, "choices", None):
    continue
  if chunk.choices and chunk.choices[0].delta.content is not None:
    print(chunk.choices[0].delta.content, end="")
```

- установил пакет опенаи (если нет)

```shell
pip3 install openai
```

- сохранил код и запустил его

```shell
python3 1.py

Lines of code define  
bridges spun from pure intent—  
infrastructure breathes.
```


Работает! 🎉

Забирайте себе и тренируйтесь с разными моделями бесплатно. ❤️

- - - 
<u>Update</u> для самых быстрых и невнимательных.

Не забывайте, что там:
<em>"Privacy. Your input and output will be recorded to provide you with this trial experience and to improve NVIDIA products and services, including AI models, in accordance with our Privacy Policy. 
Do not upload any confidential information or personal data unless expressly permitted. Your use is logged for security, fraud or abuse monitoring and shared with third party service providers for this purpose. If the demo necessarily requires the input of personal data, logging for product development purposes will be turned off."</em>
