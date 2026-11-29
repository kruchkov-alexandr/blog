---
title: "#413"
date: 2026-11-09T08:30:01
lastmod: 2026-11-09T08:31:03
tags: ["kubernetes", "devops", "база"]
cover: "photo_185@09-11-2026_08-30-01.jpg"
telegram_id: 413
telegram_url: "https://t.me/makebreakreflect/413"
---

![](photo_185%4009-11-2026_08-30-01.jpg)

[\#kubernetes](../../../tags/kubernetes/) [\#devops](../../../tags/devops/) [\#база](../../../tags/%D0%B1%D0%B0%D0%B7%D0%B0/)

Давайте хоть немного забудем про нескончаемый поток уязвимостей и ИИстерию.
Поворчу на другое <span class="ce" data-ce="2b82b0b23a63.webm">😬</span>

Чего только не увидишь на просторах интернетов.
Ноябрь 2026, иностранная социальная сеть для поиска работы.
Пикча с

```
lifecycle:
  preStop:
    exec: 
      command: ["/bin/sleep", "10"]
```

со свежего поста собирает сотни лайков и радости людей.

А в это время KEP-3960 **просто существует**.
<https://github.com/kubernetes/enhancements/tree/master/keps/sig-node/3960-pod-lifecycle-sleep-action>

Бета с 1.30 (включено по умолчанию), GA с 1.34. Можно писать так:

```
lifecycle:
  preStop:
    sleep:
      seconds: 10
```


Зачем вообще эта пауза: пока под выкидывают из Endpoints и kube-proxy/ingress это замечают, трафик на него ещё идёт.

И дело не только в красоте.
exec запускает /bin/sleep внутри контейнера. В distroless или scratch никакого /bin/sleep нет: хук падает, паузы нет, SIGTERM прилетает сразу, пока на под ещё идёт трафик, и привет, 502.
Новый sleep выполняет сам кублет, бинарь в образе не нужен.

Кубер компьюнити каждый релиз закрывает какой-нибудь наш костыль<span class="spoiler"> и порождает пару новых</span>.
Только changelog никто не читает, а пикчи из 2019 года продолжают собирать лайки в иностранной социальной сети для поиска работы <span class="ce" data-ce="75414b485264.webm">😢</span>
