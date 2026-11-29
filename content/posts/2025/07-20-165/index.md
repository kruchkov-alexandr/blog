---
title: "На одном проекте пришла задача избавиться от IAM-кредов в подах и перейти на…"
date: 2025-07-20T12:45:54
lastmod: 2025-07-20T12:48:44
tags: ["aws", "devops", "eks", "irsa"]
telegram_id: 165
telegram_url: "https://t.me/makebreakreflect/165"
---

[\#aws](../../../tags/aws/) [\#devops](../../../tags/devops/) [\#EKS](../../../tags/eks/) [\#IRSA](../../../tags/irsa/)

На одном проекте пришла задача избавиться от IAM-кредов в подах и перейти на роли.

Есть три давно созданных EKS-кластера. Я написал Terraform-код: полиси, роль, policy attachment, service account, OIDC и всё остальное. Поправил Helm-чарт, добавив service account. Прокатил изменения по всем кластерам - всё ок.

На DEV я убрал IAM-креды из секретов, чтобы CDK перешёл на роль - всё ок. Сто раз всё проверил: секреты почистил, аппликейшены передеплоил, в AWS-консоли видно, что роль используется, IAM-креды - нет. Удалил IAM для DEV - всё работает. Повторил на STAGE - тоже всё ок.

И тут прод. Удалил креды - и всё рухнуло к чертям. Поды начали использовать роль ноды 🤡, у которой, естественно, нет доступа ко всем ресурсам AWS. Вернул креды, откатил, прод поднял, получил по щщам и начал дебажить.

Сто раз перепроверил Terraform-код - всё идентично. Проверил OIDC, IRSA, роли - всё совпадает, проблем нет. Но почему-то на проде поды не берут нужную роль.

Нырнул в документацию и пошёл шаг за шагом. Это был скучный этап, просто читал, как всё это работает в кишках. Через пару часов упёрся в мутейшн хуки.

Проверил `mutatingwebhookconfigurations`:
dev

```shell
kubectl get mutatingwebhookconfigurations | grep pod-identity-webhook
pod-identity-webhook                   
```

stage

```shell
kubectl get mutatingwebhookconfigurations | grep pod-identity-webhook
pod-identity-webhook                   
```

prod

```shell
kubectl get mutatingwebhookconfigurations | grep pod-identity-webhook
hui
```

Кто-то (или что-то) когда-то как-то удалил pod-identity-webhook на проде. Как так вышло - история умалчивает, это останется тайной. Жаль только часов дебага, когда я матчил код, роли, OIDC и IRSA, не подозревая, что мутейшн хука просто нет. <span class="ce" data-ce="42ffb69fc823.json">🚶‍♀</span>
Что делает этот вебхук? (текст украден из чата кубера):
- Добавляет переменные среды:

```
AWS_WEB_IDENTITY_TOKEN_FILE=/var/run/secrets/eks.amazonaws.com/serviceaccount
AWS_ROLE_ARN (значение берётся из аннотации к SA)
```

Добавляет в волумы:

```
- name: aws-iam-token
  projected:
    defaultMode: 420
    sources:
    - serviceAccountToken:
        audience: sts.amazonaws.com
        expirationSeconds: 86400
        path: token
...
- mountPath: /var/run/secrets/eks.amazonaws.com/serviceaccount
  name: aws-iam-token
  readOnly: true
```

И всё. Дальше куб сам выписывает SA-токен с aud: sts.amazonaws.com.

Принял быстрый фикс:
Установил cert-manager (если его не было):

```shell
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.18.2/cert-manager.yaml
```

Склонировал и развернул:

```shell
git clone https://github.com/aws/amazon-eks-pod-identity-webhook
cd amazon-eks-pod-identity-webhook
make cluster-up IMAGE=amazon/amazon-eks-pod-identity-webhook:latest
```

Проверил логи:

```shell
kubectl logs -n default -l app=pod-identity-webhook
```

Запустил тест:

```shell
kubectl run irsa-test --image=amazon/aws-cli -n production --overrides='{"spec":{"serviceAccountName":"new-sa"}}' --command -- sh -c "aws sts get-caller-identity && sleep 3600"
```

Получил:

```json
{
    "UserId": "54252523:botocore-session-2345452354",
    "Account": "2345452345",
    "Arn": "arn:aws:sts::234534524:assumed-role/expected-new-role/botocore-session-345235"
}
```

Ура, теперь поды используют новую роль. Убил тестовый под. Удалил IAM-креды, накатил снова - всё ок. 
Задача решена.🎉

.....
<em>Прошло пару дней.</em>
.....

Сижу, значит, пишу этот текст-заметку, пока не забыл, и задумался: неужели такое возможно в 2025? Зачем? Зачем, мистер Андерсон, вообще руками что-то ставить в кластер, `kubectl apply -f`??

Читаю за утренним кофе документацию, пока жена не видит:
- <https://docs.aws.amazon.com/eks/latest/userguide/eks-add-ons.html>
- <https://docs.aws.amazon.com/eks/latest/userguide/pod-id-agent-setup.html>
Дошёл до:
- <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/eks_pod_identity_association>
.
..
...
Прочитал, промолчал, набычился, посмотрел на пол, закатил глаза, надел <span class="spoiler">kubectl apply -f</span> клоунский нос <span class="ce" data-ce="8474c9908e69.webm">🤡</span> и отправил пост в телеграм.
