# Программная инженерия · четыре лабораторные работы

Учебная адаптация восьми методичек Azure DevOps к GitHub: **Wiki → Issues / Projects → Roadmap → Actions**.

## Проект

**Parts Unlimited Learning** — небольшой ASP.NET Core-портал обучения продуктам. Каталог учебников, демонстрационная выборка недавно просмотренных материалов и подача заявок на новые материалы. Это самостоятельный прототип для лабораторных, а не исходный демонстрационный проект Microsoft Parts Unlimited.

| Работа | Методички | Результат | Документация |
| --- | --- | --- | --- |
| 1 | 1.1, 1.2 | Репозиторий, Markdown, Wiki, история изменений | [Работа 1](docs/lab-1.md) |
| 2 | 2.0, 2.1, 2.2 | 14 учебных Issues, иерархия, спринты, канбан | [Работа 2](docs/lab-2.md) |
| 3 | 3 | Две учебные команды и согласованный план поставок | [Работа 3](docs/lab-3.md) |
| 4 | 4.0, 4.1 | ASP.NET-сборка, 8 HTTP-тестов, артефакт, повторный CI | [Работа 4](docs/lab-4.md) |

## Навигация

- [Wiki](https://github.com/Luce23/software-engineering-labs/wiki)
- [Задачи](https://github.com/Luce23/software-engineering-labs/issues)
- [Проекты и план поставок](https://github.com/Luce23/software-engineering-labs/projects)
- [Сборки и тесты](https://github.com/Luce23/software-engineering-labs/actions)
- [Соответствие Azure DevOps и GitHub](docs/platform-mapping.md)
- [Календарь и расчёт ёмкости](docs/planning.md)
- [Собственный runner](docs/self-hosted-runner.md)
- [Словарь и вопросы к защите](docs/defense.md)

## Запуск

Установить .NET 10 SDK и Python 3.13 или новее. Для работы приложения Python не нужен; он используется для HTTP-тестов и подготовки задач.

```sh
dotnet restore Lab.Web.csproj
dotnet build Lab.Web.csproj --configuration Release --no-restore
dotnet run --project Lab.Web.csproj --urls http://localhost:5080
```

Открыть `http://localhost:5080`. Тесты запускают отдельный экземпляр собранного приложения:

```sh
python acceptance_tests.py
```

Перед тестами остановить ранее запущенный экземпляр на порту 5080.

## Автоматизация

**Build and test** запускается при push в main и pull request. Этапы: restore → build → 8 HTTP-тестов → publish → артефакт с приложением, XML-отчётом и журналом. **Prepare lab issues** запускается вручную и идемпотентно создаёт учебные Issues, метки, milestones и связи parent/sub-issue. Временный токен Actions применяется только внутри запуска и не сохраняется.

**Self-hosted runner demonstration** запускается вручную владельцем; для него нужен собственный зарегистрированный runner с меткой `lab-builder`. Успешный облачный CI не означает, что собственный runner уже зарегистрирован.

## Границы учебной модели

Две команды представлены метками и полем Team; реальные коллеги не приглашены. Данные о времени, статусах и интеграциях служат для тренировки планирования. Реальные погодные API и API доставки не подключены. `/api/recent` — фиксированная демонстрационная выборка, без персональной истории. Заявки хранятся в памяти процесса и удаляются при его остановке.

Методички требовали Azure DevOps; принятие адаптации на GitHub определяется преподавателем. В отчётах различаются подготовленная конфигурация и фактически подтверждённые результаты.
