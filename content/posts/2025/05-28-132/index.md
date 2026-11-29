---
title: "Что у нас есть в пайплайнах?"
date: 2025-05-28T01:12:18
lastmod: 2025-11-10T18:48:26
tags: ["docker", "devsecops", "paranoia", "devops"]
telegram_id: 132
telegram_url: "https://t.me/makebreakreflect/132"
---

[\#docker](../../../tags/docker/) [\#devsecops](../../../tags/devsecops/) [\#paranoia](../../../tags/paranoia/) [\#devops](../../../tags/devops/)

Что у нас есть в пайплайнах?
Линтер питон скриптов, валидация YAML, tflint для терраформа, checkov для безопасности, git-leaks, sonarqube,  скоринг кода, sast, dast и многое другое. Миллионы всего.
Всем и всё это знакомо.

А что по `Dockerfile`?
Есть великолепный проект для простых проверок:
<https://github.com/hadolint/hadolint>

Его можно добавить в pre-commit hook
<https://github.com/hadolint/hadolint/blob/master/.pre-commit-hooks.yaml>
Можно добавить в pipeline.
Что он умеет? 
- проверка и анализ Docker на соответствие лучшим практикам
- интеграция с ShellCheck (моя любовь ❤️), но нужно не для всех
- гибкий конфиг через .hadolint.yaml
- поддержка игнора
- интеграция с CICD

Всё-всё, хватит пустых слов, что он умеет можно почитать и в документации, давайте к практике и примеру.

Добавляем его в наш основной канико(да когда ж ты умрёшь?!) имадж, используемый для сборок:

```dockerfile
FROM gcr.io/kaniko-project/executor:v1.23.1-debug

ENV TRIVY_VERSION=0.61.0 \
  CRANE_VERSION=0.19.0 \
  HADOLINT=v2.12.0

RUN wget --no-verbose https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz && \
  tar -zxvf trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz -C /kaniko && \
  rm -f trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz

RUN wget --no-verbose https://github.com/google/go-containerregistry/releases/download/v${CRANE_VERSION}/go-containerregistry_Linux_x86_64.tar.gz && \
  tar -zxvf go-containerregistry_Linux_x86_64.tar.gz -C /kaniko && \
  rm -f go-containerregistry_Linux_x86_64.tar.gz && \
  rm -f /kaniko/LICENSE /kaniko/README.md

RUN wget --no-verbose https://github.com/hadolint/hadolint/releases/download/${HADOLINT}/hadolint-Linux-x86_64 && \
  mv hadolint-Linux-x86_64 /kaniko/hadolint && \
  chmod +x /kaniko/hadolint
```


Ок, базовый имадж есть.
Теперь добавляем его в основной общий пайплайн. 
Например запускать можно так на этапе сборки имаджа.

```yaml
# Lint the Dockerfile
echo "Executing hadolint check on $dockerfilePath"
/kaniko/hadolint $dockerfilePath --error DL3006 --error DL3007 --failure-threshold error
```

Что тут проверяем?
- чтобы <u>всегда</u> стоял тег бейз имаджа
<https://github.com/hadolint/hadolint/wiki/DL3006>
- чтобы тег бейз имаджа был НЕ latest
<https://github.com/hadolint/hadolint/wiki/DL3007>

Выше пример лишь для двух проверок(полный список есть на гитхабе).
Можно использовать всё и игнорировать что-то(в комментах докерфайла например).
Как вам надо, так и делайте. Конкретно для себя мне нравятся лишь эти две проверки.

Ещё один инструмент в нашем бесконечном списке бесконечных инструментов.
