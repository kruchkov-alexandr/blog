---
title: "Спустили с небес на землю"
date: 2025-08-19T12:08:29
lastmod: 2025-08-22T23:12:59
tags: ["gitlab", "github", "secrets", "security"]
telegram_id: 187
telegram_url: "https://t.me/makebreakreflect/187"
---

[\#gitlab](../../../tags/gitlab/) [\#github](../../../tags/github/) [\#secrets](../../../tags/secrets/) [\#security](../../../tags/security/)

<strong>Спустили с небес на землю.</strong>

[Недавно я решил](https://t.me/makebreakreflect/185), что я мамкин хакер(нет), даже отправил несколько репортов, от medium до high severity.
Вот буквально сегодня в ночи получил ответ. Вкратце: "*спасибо, мы знаем, тикет закрыт, пробуйте ещё*".

Основная <u>суть</u> всех моих репортов - "*пользователь с привилегированным(не админ)/с ограниченным доступом(не админ)/со специальными не частыми у всех условиями, может получить доступ к секретам*".

Расставлю сразу свою позицию - я никого ни в чём не обвиняю, мне позиция ясна, ответы понравились, я со всем согласен. Никаких интриг, просто общение между инженером и представителями компаний.
История в 3 частях. 

<em>Часть первая, GitLab.</em>

Однажды мне надо было достать значения секрета, помеченного *Masked and Hidden*\*.
У меня были права *reporter* в этом репозитории.
Базовые вещи `echo $secret` не давали результата, там было \[MASKED\] в аутпуте.
Я просто сделал

```
  script:
    - echo "$password" | base64 > /tmp/password.txt
    - cat /tmp/password.txt
```

скопировал значение и локально выполнил команду 

```shell
echo Wml4TjRUbVdpRDAxbjdoCg== | base64 -d
ZixN4TmWiD01n7h  (естесственно это пароль для статьи, вы чо, думали я реальный напишу?)
```

Сам себя поздравляю - я могу прочитать значение секрета, помеченного *Masked and Hidden* в 2 команды.
Отмечаю, что это работает для приватных моих репозиториев, а так же для всех проектов/репозиториях, куда меня добавили - то есть во всех для организации. Проверено на SelfHosted/Cloud. 
То есть прямо сейчас ВСЕ ваши коллеги не девопсы/админы с ограниченными правами могут прочитать ВСЕ секреты в тех проектах/репозиториях, где у них есть ограниченные доступы. Даже к OpenAI и тратить токены компании или PAT к другими репозиториям с привилегированными правами(например CICD процессы GitOps между репозиториями)

На данный репорт я получаю ответ от <https://hackerone.com/>
According to current program policy, this reported finding is considered out-of-scope;
*CI/CD Variable Disclosure - as it stands, we currently see our guidance to use external secret storage as sufficient for addressing reports that rely on disclosing Masked CI/CD variables to prove impact.
It is a known security rick, based on the official document* <https://docs.gitlab.com/ci/variables/#cicd-variable-security> 
<em>As a result, I'm closing this report as Informative. Your effort is nonetheless appreciated, and we wish that you'll continue to research and submit any future security issues you find.</em>

Идем по линку и там
<em>Masking a CI/CD variable is not a guaranteed way to prevent malicious users from accessing variable values. To ensure security of sensitive information, consider using external secrets and file type variables to prevent commands such as env/printenv from printing secret variables.</em>
Gitlab.com [сотрудничает](https://about.gitlab.com/blog/gitlabs-2024-bug-bounty-year-in-review/) с <https://hackerone.com/> и значит их ответ = ответ GitLab.com.

Записываем себе - <u>гитлаб не гарантирует ничего по сохранности секретов</u>. 

<em>\* В целом данная уязвимость не новая - опытные инженеры её и так знали и пользуются втихую.
Возможно даже на других CICD</em> <em>😉</em>
