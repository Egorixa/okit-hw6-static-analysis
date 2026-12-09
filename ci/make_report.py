"""Сборка markdown-отчёта из reports/logs/*.log и *.meta."""

import os
import sys
from datetime import datetime, timezone
from pathlib import Path

STEPS = [
    ("1_black", "black"),
    ("2_flake8", "flake8"),
    ("3_cognitive", "flake8-cognitive-complexity"),
    ("4_pyrefly", "pyrefly"),
    ("5_vulture", "vulture"),
    ("6_bandit", "bandit"),
    ("7_pytest", "pytest"),
]


def read_meta(path: Path) -> dict[str, str]:
    meta = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition("=")
        meta[key] = value
    return meta


def build(logs: Path) -> str:
    rows = []
    sections = []
    all_passed = True
    for number, (step_id, name) in enumerate(STEPS, 1):
        meta_path = logs / f"{step_id}.meta"
        if not meta_path.exists():
            all_passed = False
            rows.append(f"| {number} | {name} | — | не запускалась | — |")
            continue
        meta = read_meta(meta_path)
        passed = meta["code"] == "0"
        all_passed = all_passed and passed
        status = "✅ успешно" if passed else "❌ ошибка"
        rows.append(
            f"| {number} | {name} | `{meta['command']}` "
            f"| {status} (код {meta['code']}) | {meta['seconds']} с |"
        )
        output = (logs / f"{step_id}.log").read_text(encoding="utf-8").rstrip()
        sections.append(
            f"### {number}. {name}\n\n"
            f"Команда: `{meta['command']}`, код возврата: {meta['code']}\n\n"
            f"```text\n{output or '(пустой вывод)'}\n```\n"
        )

    commit = (os.getenv("GITHUB_SHA") or "локальный запуск")[:16]
    run_url = ""
    if os.getenv("GITHUB_RUN_ID"):
        run_url = (
            f"{os.getenv('GITHUB_SERVER_URL')}/{os.getenv('GITHUB_REPOSITORY')}"
            f"/actions/runs/{os.getenv('GITHUB_RUN_ID')}"
        )
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    header = [
        "# Отчёт статического анализа (фактическая часть)",
        "",
        f"- Коммит: `{commit}`",
        f"- Дата: {now}",
    ]
    if run_url:
        header.append(f"- Запуск: {run_url}")
    header.append(f"- Итог: {'все проверки пройдены' if all_passed else 'есть ошибки'}")

    table = [
        "",
        "## Сводка",
        "",
        "| № | Проверка | Команда | Результат | Время |",
        "|---|----------|---------|-----------|-------|",
        *rows,
        "",
        "## Вывод проверок",
        "",
    ]
    return "\n".join(header + table) + "\n" + "\n".join(sections)


def main() -> int:
    logs = Path(sys.argv[1] if len(sys.argv) > 1 else "reports/logs")
    out = Path(
        sys.argv[2] if len(sys.argv) > 2 else "reports/static-analysis-report.md"
    )
    out.write_text(build(logs), encoding="utf-8")
    print(f"Отчёт записан в {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
