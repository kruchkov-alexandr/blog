---
title: "#382"
date: 2026-09-16T09:15:05
lastmod: 2026-09-16T09:17:57
tags: ["kubernetes", "aws", "devops"]
cover: "photo_163@16-09-2026_09-15-05.jpg"
telegram_id: 382
telegram_url: "https://t.me/makebreakreflect/382"
---

![](photo_163%4016-09-2026_09-15-05.jpg)

[\#kubernetes](../../../tags/kubernetes/) [\#aws](../../../tags/aws/) [\#devops](../../../tags/devops/) 

Новости из моей страны Слоупокии.

Наконец-то руки дошли до новых фичей кубернетиса <u>1.35+</u>.
Одна из фичей - <u>менять на ходу, без рестарта пода, некоторые параметры. </u>
Я тестировал не все, лишь то, что мне было интересно.

Никаких средств автоматизации не хотел использовать, захотелось попробовать руками.
Короче это работает, ребята. Прикольно.

Пилим под без деплоймента

```shell
cat <<'EOF' | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: resize-demo
spec:
  containers:
    - name: nginx
      image: nginx:alpine
      resizePolicy:
        - resourceName: cpu
          restartPolicy: NotRequired
        - resourceName: memory
          restartPolicy: NotRequired
      resources:
        requests:
          cpu: "100m"
          memory: "64Mi"
        limits:
          cpu: "200m"
          memory: "128Mi"
EOF
```

получаем
`pod/resize-demo created`

смотрим реквесты лимиты и restartCount ДО ресайза
`kubectl get pod resize-demo -o jsonpath='requests={.spec.containers[0].resources.requests} restarts={.status.containerStatuses[0].restartCount}{"\n"}'`
в ответе

```
requests={"cpu":"100m","memory":"64Mi"} restarts=0
```

херачим патч ресайза (без пересоздания пода!!)
`kubectl patch pod resize-demo --subresource=resize --patch '
{
  "spec": {
    "containers": [{
      "name": "nginx",
      "resources": {
        "requests": {"cpu": "250m", "memory": "128Mi"},
        "limits":   {"cpu": "500m", "memory": "256Mi"}
      }
    }]
  }
}'
`получаем`
`

```
pod/resize-demo patched
```

проверяем, что под НЕ рестартовал (RESTARTS=0, AGE не сброшен)
`kubectl get pod resize-demo`
да, рестарта нет

```
# NAME          READY   STATUS    RESTARTS   AGE
# resize-demo   1/1     Running   0          35s
```

смотрим реквесты лимиты ПОСЛЕ ресайза (spec и фактический status у kubelet)
`kubectl get pod resize-demo -o jsonpath='requests(status)={.status.containerStatuses[0].resources.requests} restarts={.status.containerStatuses[0].restartCount}{"\n"}'`
охренеть, оно поменялось!!!

```
requests(status)={"cpu":"250m","memory":"128Mi"} restarts=0
```

Ещё раз недоверчиво проверяем

```
kubectl get pod resize-demo
                                                                                                                 
NAME          READY   STATUS    RESTARTS   AGE
resize-demo   1/1     Running   0          68s
```

ну и чистим за собой

```shell
kubectl delete pod resize-demo                                                                                                                           

pod "resize-demo" deleted from default namespace
```

Проверялось на <u>v1.36.2-eks-bca9cf6</u>

Лимиты понятны и из документации и при дальнейших тестах:

- патч самого деплоймента = классик роллаут (новый RS, новый под) а вот патч конкретного пода, <u>даже если он под деплойментом</u> - работает без рестарта, только это временно - при следующем роллауте/скейле возврат к значениям из шаблона

- не работает уменьшение памяти при нагрузке (будет оом и рестарт, я проверил 😄)

- чуток разное поведение при разном resizePolicy, что очевидно

- при скейлинге/роллаут/роллбек будет возврат к старым значениям

- руками патчить анреал, там джейсон, это не по-человечески

Пока не понятно как это использовать,<span class="spoiler"> ну камон, я не работаю напрямую с подами</span>.
Короче фича прикольная, надо будет глубже с VPA поиграться.
VPA как раз будет править на уровне подов, а не на уровне деплоймента

*Предполагаю*, что эта фича вкупе с

- VPA 

- нехваткой физических ресурсов в финтехе на проектах

- JAVA стеком с их высоким usage во время холодного старта и не высоким usage в последствии   

Будет весьма востребована.

<https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-eks-distro-kubernetes-version-1-36/>
