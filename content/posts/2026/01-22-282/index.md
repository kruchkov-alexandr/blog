---
title: "Никакого рокетсайнса или, прости господи, лайфхаков, просто делюсь наблюдением"
date: 2026-01-22T15:06:40
lastmod: 2026-01-22T15:10:33
tags: ["devops", "git"]
telegram_id: 282
telegram_url: "https://t.me/makebreakreflect/282"
---

[\#devops](../../../tags/devops/) [\#git](../../../tags/git/)

Никакого рокетсайнса или, прости господи, лайфхаков, просто делюсь наблюдением.

Последние месяцы для работы со схемами/диаграммами вместо привычных ресурсов (draw.io excalidraw.com diagrams.mingrammer.com) перешёл на связку:
- любой AI ассистент, любая модель
- markdown файл <https://www.markdownguide.org/>
- mermaid фреймворк <https://mermaid.js.org/>

Поддержка mermaid в MD файлах уже достаточно давно, а основные инструменты - VSCode, GitHub, GitLab, Cursor умеют это отображать для человека и в IDE, и в веб-браузере.
В некоторых случаях надо ставить плагин, но в некоторых уже работает и так.

Как это работает:
- я прошу ассистента нарисовать некую схему. Схема может быть обычная flowchart, может быть state, sequence или что-то другое
- в основном README.md или CLAUDE.md появляется блок кода, который отлично лежит в md файле и при этом
- - схема видна в IDE через preview режим
- - схема видна в браузере на страницах GitHub/GitLab
- - <u>схема понятна любой нейронке</u>
- самое главное, это прозрачно и для меня и нейронка понимает что хочет, чтобы изменение кода было корректным
- ну и всё это в git репозитории

Рандомный пример промпта:

```
Нарисуй flowchart в mermaid, который показывает, как Pod с toleration scheduling'ится на tainted node в Kubernetes
```


Рандомный пример кода (в файлах формата `*.md`)

```mermaid
graph TB
    subgraph "Node Pool"
        N1[Node 1<br/>No Taint]
        N2[Node 2<br/>Taint: dedicated=app:NoSchedule]
        N3[Node 3<br/>Taint: dedicated=app:NoSchedule]
    end

    subgraph "Pods"
        P1[Pod A<br/>No Toleration]
        P2[Pod B<br/>Toleration: dedicated=app]
        P3[Pod C<br/>No Toleration]
    end

    P1 -->|Can Schedule| N1
    P1 -.->|Cannot Schedule| N2
    P1 -.->|Cannot Schedule| N3

    P2 -->|Can Schedule| N1
    P2 -->|Can Schedule| N2
    P2 -->|Can Schedule| N3

    P3 -->|Can Schedule| N1
    P3 -.->|Cannot Schedule| N2
    P3 -.->|Cannot Schedule| N3

    style N1 fill:#E8F5E9,stroke:#4CAF50,stroke-width:2px,color:#1B5E20
    style N2 fill:#FCE4EC,stroke:#E91E63,stroke-width:2px,color:#880E4F
    style N3 fill:#FCE4EC,stroke:#E91E63,stroke-width:2px,color:#880E4F
    style P1 fill:#E3F2FD,stroke:#2196F3,stroke-width:2px,color:#0D47A1
    style P2 fill:#E3F2FD,stroke:#2196F3,stroke-width:2px,color:#0D47A1
    style P3 fill:#E3F2FD,stroke:#2196F3,stroke-width:2px,color:#0D47A1
```

Результат на скриншоте (GitHub + Cursor IDE).
Сами промпт/схема просто рандомно-мусорная, лишь для примера.

Можно рисовать что угодно:
- схема инфры
- как работает хэндшейки бэкенда
- логика распределения подов по нод группам в кубере
- как работает самописный оператор
- sequence diagram, как микросервисы общаются при отказе базы
и так далее.

Связка мне нравится, я думаю многие это используют.
Если ещё не пробовали - начните.

Мы итак многие инженерные вещи переусложнили.
Хочется хотя бы с диаграммами и схемами сделать всё проще.

![](1.png)
