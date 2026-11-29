---
title: "Сорри за частые посты сегодня☔️"
date: 2026-05-08T17:01:38
lastmod: 2026-05-08T17:09:51
tags: ["aws", "eks", "kubernetes", "bottlerocket", "troubleshooting", "security", "linux", "cve"]
telegram_id: 326
telegram_url: "https://t.me/makebreakreflect/326"
---

[\#aws](../../../tags/aws/) [\#eks](../../../tags/eks/) [\#kubernetes](../../../tags/kubernetes/) [\#bottlerocket](../../../tags/bottlerocket/) [\#troubleshooting](../../../tags/troubleshooting/) [\#security](../../../tags/security/) [\#linux](../../../tags/linux/) [\#CVE](../../../tags/cve/)

<span class="spoiler">Сорри за частые посты сегодня</span><span class="spoiler">☔️</span>

Пока я был в отпуске и спал, снова сломали все интернеты.

В мае 2026 вышла пара свежих уязвимостей ядра linux в ос
- первая: CVE-2026-31431, она же Copy Fail 
<https://copy.fail> 
- вторая: Dirty Frag, смежная к первой
<https://github.com/V4bel/dirtyfrag> 

Обе уязвимости это локальное повышение привилегий (LPE). 
То есть если кто-то запустил код на вашей ноде, он может стать рутом. 
В контексте Kubernetes это означает выход из контейнера на хост.

Первым делом пошёл смотреть, а вообще мы уязвимы или нет.
<u>Способ 1: </u>

```shell
kubectl debug node/<имя_ноды> -it --image=busybox -- sh
```

Внутри:

```
chroot /host modprobe algif_aead
```


Если в ответ получаете:

```
modprobe: ERROR: could not insert 'algif_aead': Operation not permitted
```

Вы не уязвимы на практике, даже если версия AMI старая.
Если модуль загрузился без ошибок, уязвимы, читайте дальше.

<u>Способ 2: </u>через SSM напрямую на ноду (<strong>только для Bottlerocket)</strong>
Это нативный способ для Bottlerocket. 
Я писал об этом не раз, искать по тегу  [\#bottlerocket](../../../tags/bottlerocket/)

Подключаемся к ноде и проверяем модули:

```shell
cat /proc/modules | grep -E 'algif_aead|esp4|esp6|rxrpc'
```

Если пусто, модули не загружены.
Пробуем загрузить принудительно:

```
modprobe algif_aead
```

Если Operation not permitted, не уязвимы.

Почему у нас не сработало, хотя версия ядра старая
У нас EKS с Bottlerocket AMI. 
Bottlerocket по умолчанию запускается с 

```
kernel.lockdown = integrity.
```

В этом режиме загрузка не подписанных модулей через modprobe из пространства пользователя запрещена.
То есть Copy Fail + Dirty Frag требуют загрузить модуль algif\_aead (или esp4/esp6/rxrpc как обход), но lockdown просто не даёт это сделать.

Это не значит, что можно расслабиться. 
Это значит, что есть один слой защиты. 
Defence-in-depth требует добавить второй явный слой и всё равно обновить ядро.

Что делать в любом случае: явно блокируем модули
Независимо от того уязвимы вы или нет, правильнее явно запретить загрузку этих модулей. 
Один lockdown это хорошо, но явный запрет лучше.

Bottlerocket (Terraform, launch template + user data):
Добавляем в bottlerocket.tpl:

```lua
[settings.kernel]
lockdown = "integrity"

[settings.kernel.modules.algif_aead]
allowed = false

[settings.kernel.modules.esp4]
allowed = false

[settings.kernel.modules.esp6]
allowed = false

[settings.kernel.modules.rxrpc]
allowed = false
```

Это работает на уровне Bottlerocket API. 
Он сам создаст нужные записи в /etc/modprobe.d/ при старте ноды.

Если у вас Karpenter, то добавляете в NodeClass или EC2NodeClass в секцию userData аналогичный блок для вашего distro. 
Если у вас самописные Terraform-модули для нод-групп, то смотрите где у вас формируется user\_data для launch template. 
Добавляете туда блок выше. 
Паттерн один и тот же, разница только в синтаксисе шаблона.

Как проверить что всё применилось
Для Bottlerocket есть нативный способ: через apiclient прямо с ноды, без debug подов и без sheltie. 
Работает через SSM send-command из любого места где есть aws cli.

Узнаём instance ID:

```shell
kubectl get node <имя_ноды> -o jsonpath='{.spec.providerID}' | sed 's|.*\/||'
```

Запускаем команду через SSM:

```shell
aws ssm send-command \
  --instance-ids <instance-id> \
  --document-name "AWS-RunShellScript" \
  --parameters 'commands=["apiclient get settings.kernel"]' \
  --region us-east-1
```


Смотрим результат:

```shell
aws ssm get-command-invocation \
  --command-id <command-id> \
  --instance-id <instance-id> \
  --region us-east-1 \
  --query 'StandardOutputContent' \
  --output text
```

Если всё применилось, увидите:

```json
{
  "settings": {
    "kernel": {
      "lockdown": "integrity",
      "modules": {
        "algif_aead": { "allowed": false },
        "esp4":       { "allowed": false },
        "esp6":       { "allowed": false },
        "rxrpc":      { "allowed": false }
      }
    }
  }
}
```


Если патч не применён, только lockdown, без modules:

```json
{
  "settings": {
    "kernel": {
      "lockdown": "integrity"
    }
  }
}
```


Это показывает конфиг именно так, как его видит сама OS. 
Лучше чем смотреть файлы руками.
Можно спать дальше <span class="ce" data-ce="c136e270b742.webm">🛌</span>
