# ЛР4 по ИПР

- [counter](counter/README.md) — приложение, тесты, Compose, Nginx и `.gitlab-ci.yml`.
- [ci-templates](ci-templates/README.md) — шаблоны тестирования, сборки и проверки образа.
- [Отчёт](counter/REPORT.md) — добавьте ссылки на два проекта в GitLab.

Если используете готовые папки «лаб 4 ипр» с рабочего стола, переходите к публикации в GitLab. Если скачали файлы с GitHub, сначала скопируйте `counter` и `ci-templates` за пределы `ipr-labs`. В каждой папке выполните `git init`, укажите имя и почту через `git config`, затем сделайте `git add .` и `git commit -m 'ЛР4 по ИПР'`. В `ci-templates` поставьте тег командой `git tag v1`.

## Публикация в GitLab МАИ

1. Создайте два пустых проекта `ci-templates` и `counter` в одной группе или в одном личном пространстве. Тогда `.gitlab-ci.yml` найдёт `ci-templates` через `$CI_PROJECT_NAMESPACE`.
2. Откройте PowerShell в папке `ci-templates`. Возьмите адрес клонирования этого проекта из меню **Code** и подставьте его в первую команду. Отправьте файлы и тег `v1` перед публикацией приложения.

   ```powershell
   git remote add origin 'АДРЕС_РЕПОЗИТОРИЯ_С_ШАБЛОНАМИ'
   git push -u origin HEAD:main
   git push origin v1
   ```

3. Дайте обоим участникам пары и `@ravarygin` доступ к обоим проектам. Для запуска пайплайна с закрытыми шаблонами участнику нужен доступ к `ci-templates`.
4. Заполните `REPORT.md`. В PowerShell из папки `counter` отправьте проект приложения, подставив его адрес из **Code**.

   ```powershell
   git config user.name 'ВАШЕ ИМЯ И ФАМИЛИЯ'
   git config user.email 'ВАША ПОЧТА В GITLAB'
   git add REPORT.md
   git commit -m 'Заполнить отчёт ЛР4'
   git remote add origin 'АДРЕС_РЕПОЗИТОРИЯ_СЧЁТЧИКА'
   git push -u origin HEAD:main
   ```

5. Откройте **Build → Pipelines** в `counter`. Для `build` и `check` нужен GitLab Runner с поддержкой Docker-in-Docker. На защите откройте успешный пайплайн, покажите `counter.tar` у `build` и строку `Loaded image` в логе `check`.

## Что объяснить на защите

- `include` подключает два файла из соседнего проекта. `ref` фиксирует версию `v1`, а `extends` применяет нужный шаблон к каждой джобе.
- `unit` и `integration` находятся в одной стадии и могут идти одновременно. `build` стоит в следующей стадии и ждёт оба результата.
- `docker save` записывает образ в архив. Через `needs` джоба `check` получает этот архив. `docker load` проверяет, что из него можно восстановить образ. На этом джоба заканчивается.
