---
title: "Все мы живём в привычках"
date: 2026-04-21T14:04:37
lastmod: 2026-04-21T14:14:56
tags: ["terraform", "aws", "iac", "devops"]
telegram_id: 319
telegram_url: "https://t.me/makebreakreflect/319"
---

[\#terraform](../../../tags/terraform/) [\#AWS](../../../tags/aws/) [\#IaC](../../../tags/iac/) [\#devops](../../../tags/devops/)

Все мы живём в привычках. 
Как однажды научили - так и делаем, словно котики, повторяющие одно и то же всю жизнь.

Учили поднимать руку, чтобы постучать в дверь. 
А можно стучать кистью, не поднимая руку. 
Мелочь, но никто не задумывается, потому что "так делается".

Когда у нас с супругой появилась посудомоечная машина, я внимательно читал инструкции - и от самой техники, и от капсул. 
Тогда были капсулы со специальным покрытием, которое нужно было срывать перед загрузкой. 
Потом она купила новые капсулы с плёнкой, которая растворяется от воды сама, и положила их в старую коробку - удобная была. 
Я об этом не знал. 
И каждый раз, словно дурачок, аккуратно срывал плёнку перед загрузкой. 
Ну скажем сильно больше одного дня я так делал) Сильно больше)
Ведь меня так научили. Да и коробка - та же самая.

Вот так и в нашем айти.

Когда меня учили Terraform и в проекте были накликанные руками ресурсы, объясняли процесс примерно так: пишешь код ресурса, потом идёшь на registry.terraform.io, находишь нужный ресурс, листаешь вниз до секции Import - там написано в каком формате передавать ID (у каждого ресурса свой синтаксис, угадай с первого раза). 
Потом идёшь в AWS консоль за нужным ARN или именем ресурса. Возвращаешься, запускаешь команду:

```shell
terraform import aws_iam_role.eks_node_role eks-node-role-production
```

Делаешь план, убираешь дрифт. Следующий ресурс - снова на сайт, снова читаешь синтаксис, снова в консоль за ARN:

```shell
terraform import aws_iam_role_policy_attachment.eks_worker_node_policy \
  eks-node-role-production/arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy
```

И так для каждого накликанного ресурса, по одному. 

Ну я как обезьянка и повторял. 
IAM роль? `terraform import`. 
Политика? `terraform import.` 
Node group? `terraform import`. 
Пять ресурсов - пять итераций, пять заходов на сайт.

Оказывается, с Terraform 1.5 (лето 2023, и да, я снова не знал <span class="ce" data-ce="b0ed5785a407.webm">🚬</span>) есть блок import прямо в коде. 
Без отдельных команд.
Без итераций.
Без "а я точно не забыл что-то запустить".

```
import {
  to = aws_iam_role.eks_node_role
  id = "eks-node-role-production"
}
resource "aws_iam_role" "eks_node_role" {
  name = "eks-node-role-production"
  ...
}

import {
  to = aws_iam_role_policy_attachment.eks_worker_node_policy
  id = "eks-node-role-production/arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy"
}
resource "aws_iam_role_policy_attachment" "eks_worker_node_policy" {
  role       = aws_iam_role.eks_node_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy"
}
```


Запускаешь обычный `terraform apply` - он сам всё импортирует. 
Это в коде, видно в PR, и при потере стейта не нужно вспоминать, что и как импортировать.
Документация прямо внутри конфига.

Import block не избавляет от необходимости знать ID формат, <u>он просто убирает CLI-танцы.</u>
Важно: import block выполняется только если ресурса нет в state.
После успешного импорта его можно удалить - он больше не нужен.

А если совсем не хочется писать конфиг руками - можно ещё и сгенерировать его через 

```shell
terraform plan -generate-config-out=generated.tf
```


Так и живём. 
Срываем саморастворяющуюся плёнку с капсул, хотя давно этого делать не нужно.
