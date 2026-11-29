---
title: "Простая напоминалка (в том числе и себе) на 2026-2027 годы про TLS‑сертификаты"
date: 2026-03-18T13:05:05
lastmod: 2026-03-18T13:06:41
tags: ["devops", "certificate"]
telegram_id: 308
telegram_url: "https://t.me/makebreakreflect/308"
---

[\#devops](../../../tags/devops/) [\#certificate](../../../tags/certificate/)

Простая напоминалка (в том числе и себе) на 2026-2027 годы про TLS‑сертификаты.

Надеюсь, все избегут инцидентов с "протухшими" сертификатами в продакшене: 
сроки жизни постепенно режут, и <u>первая большая итерация начинается уже сейчас.</u>

Кратко по таймлайну (публичные TLS, CA/B Forum):

```
398 > 200 дней (с марта 2026) > 100 дней (с 2027) > 47 дней (с 2029).
```

Параллельно сокращают сроки повторного DCV, к 2029 <u>остаётся до ~10 дней на переиспользование проверки домена.</u>

<u>CA (официальные анонсы и FAQ):</u>
- DigiCert - переход на 199‑дневные сертификаты:
<https://knowledge.digicert.com/alerts/public-tls-certificates-199-day-validity>
- DigiCert - FAQ по срокам валидности:
<https://www.digicert.com/faq/tls-ssl-certificate-validity>
- Sectigo - про риски и 200‑дневную валидность:
<https://www.sectigo.com/blog/200-day-ssl-certificate-expiration-risk>
- GlobalSign - 199‑дневные сертификаты с марта 2026:
<https://www.nicsrs.com/blog/globalsign-199-day-ssl-certificate-validity-2026>

<u>ACME / Let’s Encrypt и короткоживущие серты (думаю такое у многих):</u>
- Let’s Encrypt: с 90 до 45 дней, общий план:
<https://letsencrypt.org/2025/12/02/from-90-to-45.html>
- Разбор перехода на 45‑дневные серты:
<https://www.certkit.io/blog/45-day-certificates>
- Let’s Encrypt: 6‑дневные и IP‑сертификаты (интересно в контексте мира с 47 днями):
<https://www.helpnetsecurity.com/2026/01/20/lets-encrypt-6-day-tls-certificates>
<https://letsencrypt.org/2026/03/11/shorter-certs-certbot>

<u>Инструменты и автоматизация:</u>
- cert-manager (релизы, где можно отслеживать поддержку коротких сроков, ACME и т.д.):
<https://cert-manager.io/docs/releases/>

<u>Хорошие обзоры по общему таймлайну 398 \> 47 дней и подготовке:</u>
- Гайд по адаптации к 47‑дневным сертификатам:
<https://www.centralnicreseller.com/47-day-ssl-certificates-validity-adaptation-guide-for-businesses>
- Обзор сокращения сроков и влияния на процессы:
<https://www.eginnovations.com/blog/ssl-tls-certificate-lifetimes-to-reduce-to-47-days>

Эпоха "раз в год продлил и забыл" заканчивается.

<span class="spoiler">Владельцам приватных внутренних УЦ в изолированных контурах можно пока расслабиться </span><span class="spoiler">😬</span><span class="spoiler"> - эти правила касаются именно публичных TLS.</span>

![](photo_131%4018-03-2026_13-05-05.jpg)
