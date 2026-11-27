# Соответствие заданий Azure DevOps и GitHub

| Требование методички | Реализация на GitHub | Ограничение / отличие |
| --- | --- | --- |
| Организация, проект, Git | Публичный репозиторий Luce23/software-engineering-labs | Используется личный аккаунт; отдельная организация не обязательна для учебного аналога |
| Приглашение 3–5 коллег | Repository collaborators | Адреса / логины не предоставлены; приглашения не отправлялись |
| Project Wiki | GitHub Wiki | Бесплатная встроенная Wiki используется в публичном репозитории |
| Дерево страниц и `.order` | Ссылки и `_Sidebar` в Wiki | `.order` специфичен для Azure; в GitHub порядок задаётся списком ссылок |
| Публикация репозитория Docs как Wiki | Версионируемые Markdown-файлы docs + отдельная Wiki | В GitHub нет той же команды Publish code as wiki; это два связанных хранилища документации |
| Demo Generator / Parts Unlimited | seed_issues.py + собственный ASP.NET-прототип | Генератор Azure не запускается; учебные данные создаёт GitHub Actions |
| Epic → Feature → PBI → Task | Issues с метками типа и parent/sub-issues | Иерархия реализует смысл, но не наследует типы рабочего процесса Azure |
| Areas / команды | Метки team:* и поле Team | Это учебные группы работ, не созданные реальные GitHub Teams |
| Iterations | Iteration-поля Projects + milestones | Milestone хранит дату окончания; полноценную шкалу дат задаёт Projects |
| Remaining work / Activity | Числовое поле Estimate в часах; Activity указана в описании Issues | Поля GitHub не рассчитывают отпуск сотрудника автоматически |
| Capacity / Days off | Явный расчёт в planning.md | Прямой перенос панели Azure Capacity не выполняется |
| Kanban, QA, WIP, expedite | Board: статусы, лимит QA = 1, метка expedite | Внутри QA нет подколонок Doing/Done Azure; критерий готовности записан в описании статуса |
| Dashboard / Queries | Сохранённые представления и Insights | Отдельная панель виджетов Azure не переносится буквально |
| Наследуемый My Scrum, Ticket ID | Пользовательское поле Ticket ID | GitHub не воспроизводит механизм наследования процессов Scrum Azure |
| Delivery Plans | Roadmap с датами и группировкой по Team | Даты и зависимости согласуются в учебном плане |
| Agent pool / Capabilities | Self-hosted runner / labels | Метка lab-builder — аналог пользовательской capability |
| Классический Build pipeline | YAML-workflow Actions | Вместо классического редактора Azure — YAML |
| NuGet → build → test → artifact | dotnet restore/build, HTTP tests, dotnet publish, upload-artifact | Тестируется ASP.NET Core-прототип, а не старый ASP.NET 4.5 Parts Unlimited |
| CI после правки Index.cshtml | CI после правки текста страницы в Program.cs | Страница реализована минимальным ASP.NET endpoint без Razor |

## Источники

- [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects)
- [Итерации и планирование](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/quickstart-for-projects)
- [Roadmap](https://docs.github.com/en/issues/planning-and-tracking-with-projects/customizing-views-in-your-project/customizing-the-roadmap-layout)
- [Лимиты колонок](https://docs.github.com/en/issues/planning-and-tracking-with-projects/customizing-views-in-your-project/customizing-the-board-layout)
- [GitHub Wiki](https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis)
- [GitHub Actions](https://docs.github.com/en/actions/get-started/understand-github-actions)
- [Поддерживаемые версии .NET](https://learn.microsoft.com/en-us/dotnet/core/releases-and-support)

Выбран .NET 10 LTS; требование .NET 8 из файла 2.0 относилось к генератору Azure, который в этой адаптации заменён.
