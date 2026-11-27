"""Show individual acceptance tests on GitHub Actions' Summary page."""
import os
from pathlib import Path
from xml.etree import ElementTree as ET


TITLES = {
    "test_home_has_russian_title": "Главная страница и русский заголовок",
    "test_health": "Доступность приложения",
    "test_tutorial_catalog": "Каталог учебников",
    "test_tutorial_lookup_and_missing_id": "Поиск учебника и ответ 404",
    "test_recent_is_subset_of_catalog": "Список недавно просмотренных учебников",
    "test_create_and_read_material_request": "Создание и чтение заявки",
    "test_invalid_request_topics": "Отклонение некорректных заявок",
    "test_missing_request_returns_404": "Ответ 404 для отсутствующей заявки",
}


def cell(value):
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ").replace("<", "&lt;")


def build_summary(report, outcome):
    lines = ["# Результаты автоматических тестов", ""]
    if not report.exists():
        return "\n".join(lines + [
            "⚠️ Отчёт тестов не создан. Проверки могли не запуститься или приложение не смогло запуститься.",
            f"Состояние этапа тестирования: **{cell(outcome)}**. Откройте журнал задания build.", ""])
    root = ET.parse(report).getroot()
    cases = root.findall("testcase")
    failures = int(root.get("failures", 0))
    errors = int(root.get("errors", 0))
    skipped = sum(case.find("skipped") is not None for case in cases)
    failed_cases = sum(case.find("failure") is not None or case.find("error") is not None for case in cases)
    passed = len(cases) - failed_cases - skipped
    all_passed = bool(cases) and failures == errors == skipped == 0 and outcome == "success"
    lines += [
        "**✅ Все проверки пройдены**" if all_passed else "**⚠️ Есть ошибки или незавершённые проверки**",
        "", f"Всего: **{len(cases)}** · Пройдено: **{passed}** · Не пройдено: **{failed_cases}** · Пропущено: **{skipped}**",
        f"Ошибок проверок: **{failures}** · Ошибок выполнения: **{errors}** · Этап тестирования: **{cell(outcome)}**",
        "", "| Проверка | Результат | Время, с |", "|---|---|---:|",
    ]
    for case in cases:
        name = case.get("name", "Без названия")
        key = name.split(" ", 1)[0]
        title = TITLES.get(key, name)
        failed = case.find("failure") is not None or case.find("error") is not None
        status = "❌ Ошибка" if failed else "⏭️ Пропущен" if case.find("skipped") is not None else "✅ Пройден"
        lines.append(f"| {cell(title)} | {status} | {cell(case.get('time', '—'))} |")
    lines += ["", "Код проверок: `acceptance_tests.py` в репозитории.",
              "Подробности — в этапе **Run HTTP acceptance tests / Run acceptance tests**; XML-отчёт и журнал доступны в **Artifacts**.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    markdown = build_summary(Path("artifacts/test-results.xml"), os.environ.get("TEST_STEP_OUTCOME", "unknown"))
    Path("artifacts").mkdir(exist_ok=True)
    Path("artifacts/test-summary.md").write_text(markdown, encoding="utf-8")
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        with open(target, "a", encoding="utf-8") as summary:
            summary.write(markdown)
    else:
        print(markdown)
