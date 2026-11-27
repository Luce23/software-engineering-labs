"""Idempotent preparation of a dedicated educational repository through GitHub REST API.

Run only in the manually dispatched Prepare lab issues workflow. The temporary
GITHUB_TOKEN is passed by Actions and is never stored in repository files.
"""
import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen

LABELS = {
    "epic": ("5319e7", "Большая цель проекта"),
    "feature": ("1d76db", "Функциональность продукта"),
    "pbi": ("0e8a16", "Пользовательское требование"),
    "task": ("c5def5", "Конкретная работа"),
    "данные": ("fbca04", "Работа с данными"),
    "ux": ("d4c5f9", "Пользовательский опыт"),
    "expedite": ("d93f0b", "Ускоренная дорожка"),
    "team:PUL-Web": ("007f8b", "Учебная команда веб-разработки"),
    "team:External integrations": ("bf6ac4", "Учебная команда внешней интеграции"),
    "lab:1": ("bfdadc", "Проект и документация"),
    "lab:2": ("bfdadc", "Планирование и канбан"),
    "lab:3": ("bfdadc", "Календарь поставок"),
    "lab:4": ("bfdadc", "Автоматическая сборка"),
}

# key, title, type, parent, milestone, hours, activity, team, acceptance criteria
ITEMS = [
    ("EP-01", "Обучение продуктам", "epic", None, "Sprint 2", 0, "Planning", "PUL-Web", "Сформирован раздел обучения, доступны учебники и подача заявки на материал."),
    ("FE-01", "Осваиваем дашборды", "feature", "EP-01", "Sprint 2", 0, "Planning", "PUL-Web", "Пользователь находит новые и недавно просмотренные учебники и запрашивает материалы."),
    ("PBI-01", "Как клиент, я хочу просмотреть новые учебники", "pbi", "FE-01", "Sprint 2", 0, "Development", "PUL-Web", "GET /api/tutorials возвращает каталог; главная страница показывает материалы."),
    ("PBI-02", "Как клиент, я хочу видеть недавно просмотренные учебники", "pbi", "FE-01", "Sprint 2", 0, "Development", "PUL-Web", "Демонстрационный GET /api/recent возвращает первые два материала. Персональная история вне объёма прототипа."),
    ("PBI-03", "Как клиент, я хочу запрашивать новые материалы", "pbi", "FE-01", "Sprint 2", 0, "Development", "PUL-Web", "POST /api/material-requests принимает корректную тему и возвращает 201; неверные значения дают 400."),
    ("TASK-01", "Добавить страницу для самых последних учебников", "task", "PBI-01", "Sprint 2", 5, "Development", "PUL-Web", "На главной странице есть карточки учебников; HTTP-тест главной страницы проходит. Для демонстрации перегрузки оценка меняется 5 → 8 часов."),
    ("TASK-02", "Оптимизация запроса к данным для последних учебников", "task", "PBI-01", "Sprint 2", 3, "Design", "PUL-Web", "Описать выборку и проверить уникальность идентификаторов; API возвращает только необходимые поля."),
    ("TASK-03", "Проверить валидацию заявок на учебные материалы", "task", "PBI-03", "Sprint 3", 2, "Testing", "PUL-Web", "Пустая тема, пробелы, null и строка более 200 символов отклоняются с 400; корректная заявка читается по Location."),
    ("EXT-01", "Интеграция с метеорологической службой", "pbi", None, "Iteration 51", 4, "Development", "External integrations", "Учебная плановая задача: описать контракт погоды. Реальная интеграция не реализована и не требуется для демонстрации календаря."),
    ("EXT-02", "Интеграция с корпоративными данными доставок", "pbi", None, "Iteration 50", 6, "Development", "External integrations", "Учебная плановая задача: подготовить контракт статуса доставки до начала зависимой работы WEB-01."),
    ("WEB-01", "Отслеживание доставки посылок", "pbi", None, "Sprint 4", 8, "Development", "PUL-Web", "Учебная плановая задача. Начало после завершения EXT-02; перенос из Sprint 1 в Sprint 4 устраняет конфликт сроков."),
    ("DOC-01", "Подготовить Wiki и описание окружения", "task", None, "Sprint 1", 2, "Documentation", "PUL-Web", "Есть главная Wiki, начало работы, окружение разработки и история правки TFS → GitHub."),
    ("CI-01", "Настроить сборку, тесты и публикацию артефакта", "task", None, "Sprint 2", 3, "Development", "PUL-Web", "Build and test: restore → build → HTTP tests → publish → artifact; косметический коммит автоматически вызывает повторный запуск."),
    ("AGENT-01", "Зарегистрировать собственный runner lab-builder", "task", None, "Sprint 3", 2, "Operations", "PUL-Web", "Пользователь регистрирует собственный runner; метки self-hosted и lab-builder; ручной workflow завершается на нём. До регистрации остаётся открыто."),
]


def api(method, path, payload=None):
    req = Request("https://api.github.com" + path,
                  data=None if payload is None else json.dumps(payload).encode(),
                  method=method, headers={
                      "Authorization": "Bearer " + os.environ["GH_TOKEN"],
                      "Accept": "application/vnd.github+json",
                      "X-GitHub-Api-Version": "2022-11-28",
                      "Content-Type": "application/json",
                  })
    with urlopen(req, timeout=30) as response:
        content = response.read()
        return json.loads(content) if content else None


def pages(path):
    result = []
    for page in range(1, 100):
        sep = "&" if "?" in path else "?"
        rows = api("GET", f"{path}{sep}per_page=100&page={page}")
        result.extend(rows)
        if len(rows) < 100:
            return result
    raise RuntimeError("Pagination safety limit reached")


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    base = "/repos/" + repo
    existing_labels = {row["name"] for row in pages(base + "/labels")}
    for name, (color, description) in LABELS.items():
        if name not in existing_labels:
            api("POST", base + "/labels", dict(name=name, color=color, description=description))
    due = {
        "Sprint 1": "2026-11-20", "Sprint 2": "2026-12-04",
        "Sprint 3": "2026-12-18", "Sprint 4": "2027-01-01",
        "Iteration 50": "2026-12-11", "Iteration 51": "2027-01-01",
    }
    milestones = {row["title"]: row for row in pages(base + "/milestones?state=all")}
    for title, date in due.items():
        if title not in milestones:
            milestones[title] = api("POST", base + "/milestones", {
                "title": title, "due_on": date + "T18:00:00Z",
                "description": "Учебный календарный план; даты являются параметрами демонстрации."})
    issues = {row["title"].split("]", 1)[0].lstrip("["): row
              for row in pages(base + "/issues?state=all") if "pull_request" not in row}
    for key, title, kind, parent, sprint, hours, activity, team, criteria in ITEMS:
        if key in issues:
            print(f"Reuse {key}: #{issues[key]['number']}")
            continue
        labels = [kind, "team:" + team, "lab:3" if key.startswith(("EXT", "WEB")) else
                  "lab:1" if key.startswith("DOC") else "lab:4" if key.startswith(("CI", "AGENT")) else "lab:2"]
        if key == "PBI-01":
            labels += ["данные", "ux"]
        if key == "PBI-02":
            labels += ["expedite"]
        body = (f"## Назначение\n{title}\n\n## Критерии приёмки\n{criteria}\n\n"
                f"## Плановые параметры\n- Код: {key}\n- Тип: {kind}\n- Команда: {team}\n"
                f"- Итерация: {sprint}\n- Remaining work: {hours} ч\n- Activity: {activity}\n"
                f"- Ticket ID: PUL-{key}\n\nЭто учебные данные для лабораторных работ; плановый статус не подтверждает выполнение функции.\n")
        if parent:
            body += f"\nРодитель: #{issues[parent]['number']}\n"
        if key == "WEB-01":
            body += f"\nЗависит от: #{issues['EXT-02']['number']} (EXT-02).\n"
        issue = api("POST", base + "/issues", dict(title=f"[{key}] {title}", body=body,
                    labels=labels, assignees=[repo.split('/')[0]], milestone=milestones[sprint]["number"]))
        issues[key] = issue
        print(f"Create {key}: #{issue['number']}")
    for key, title, kind, parent, *_ in ITEMS:
        if parent:
            siblings = pages(base + f"/issues/{issues[parent]['number']}/sub_issues")
            if not any(row["id"] == issues[key]["id"] for row in siblings):
                api("POST", base + f"/issues/{issues[parent]['number']}/sub_issues",
                    {"sub_issue_id": issues[key]["id"]})
    with open(os.environ.get("GITHUB_STEP_SUMMARY", "artifacts-seed-summary.md"), "a", encoding="utf-8") as out:
        out.write("## Учебные задачи\n\n")
        for key, *_ in ITEMS:
            out.write(f"- [{key}: #{issues[key]['number']}]({issues[key]['html_url']})\n")
    print(f"Prepared {len(ITEMS)} issues, {len(LABELS)} labels and {len(due)} milestones.")


if __name__ == "__main__":
    main()
