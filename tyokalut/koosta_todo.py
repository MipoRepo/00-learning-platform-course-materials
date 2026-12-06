#!/usr/bin/env python3
"""Generoi kurssituotannon dashboardin TODO-tiedostoista.

Työkalu lukee pää-TODO:n (``todo.md``) ja jokaisen kurssin TODO-sivun
(``docs/kurssit/<id>/todo.md``). Se kirjoittaa yhteenvedon tiedostoon
``docs/kurssien-tila.md``.

Dashboard näyttää:

- tehtävämäärät ja valmiusasteen
- pää-TODO:n vaihekohtaiset luvut
- seuraavan tehtävän
- kurssien tilan ja seuraavat tehtävät
- estot ja tarkistusjonon

Käyttö:
    py -3 tyokalut/koosta_todo.py
    py -3 tyokalut/koosta_todo.py --check
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

TOOL_VERSION = "1.0"

MAIN_TODO = Path("todo.md")
COURSES_DIR = Path("tuotanto") / "kurssit"
PUBLIC_COURSES_DIR = Path("docs") / "kurssit"
DASHBOARD_PATH = Path("docs") / "kurssien-tila.md"

TASK_STATUSES = ("done", "doing", "review", "blocked", "todo")
TASK_STATUS_LABELS = {
    "done": "valmis",
    "doing": "työn alla",
    "review": "tarkistuksessa",
    "blocked": "estetty",
    "todo": "aloittamatta",
}

COURSE_STATUSES = {
    "luonnos",
    "tarkistettu",
    "hyväksytty",
    "viety",
    "julkaistu",
}

TASK_ID_RE = re.compile(r"^[A-Z][A-Z0-9]*-\d+$")


@dataclass
class Task:
    """Yksi TODO-taulukon tehtävä."""

    task_id: str
    title: str
    status: str
    stage: str
    priority: str | None = None
    depends_raw: str = ""
    updated: str | None = None
    done_when: str | None = None
    dependencies: list[str] = field(default_factory=list)
    external_dependencies: list[str] = field(default_factory=list)


@dataclass
class Todo:
    """Yksi TODO-tiedosto ja sen tehtävät."""

    label: str
    path: Path
    version: str | None
    date: str | None
    state: str | None
    tasks: list[Task]
    stages: list[str]


@dataclass
class Course:
    """Kurssin metadata ja TODO."""

    course_id: str
    title: str
    status: str
    public_index: bool
    todo: Todo


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Lue komentoriviparametrit."""
    parser = argparse.ArgumentParser(
        description="Generoi kurssituotannon dashboardin TODO-tiedostoista.",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Repon juurikansio (oletus: skriptin yläkansio)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Älä kirjoita tiedostoa; epäonnistu, jos dashboard on vanhentunut",
    )
    return parser.parse_args(argv)


def read_text(path: Path) -> str:
    """Lue UTF-8-tekstitiedosto ja anna selkeä virhe."""
    if not path.is_file():
        raise ValueError(f"Tiedostoa ei löytynyt: {path}")
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"Tiedostoa ei voitu lukea: {path} ({exc})") from exc


def read_json(path: Path) -> dict:
    """Lue JSON-tiedosto ja anna selkeä virhe."""
    text = read_text(path)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Virheellinen JSON tiedostossa {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"Tiedoston {path} juuren pitää olla JSON-objekti.")
    return data


def require_text(data: dict, key: str, where: str) -> str:
    """Vaadi, että kenttä on ei-tyhjä merkkijono."""
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Kenttä {key!r} puuttuu tai ei ole teksti: {where}")
    return value.strip()


def clean_text(value: object) -> str:
    """Muunna arvo yhden rivin tekstiksi."""
    if value is None:
        return "–"
    text = str(value).replace("\r", " ").replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text or "–"


def escape_markdown(value: object) -> str:
    """Turvallinen teksti Markdown-taulukkoon."""
    text = clean_text(value)
    text = text.replace("\\", "\\\\")
    text = text.replace("|", "\\|")
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    return text


def split_table_row(line: str) -> list[str]:
    """Pilko Markdown-taulukon rivi soluiksi ja pura kenoviivakorvaukset."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]

    cells: list[str] = []
    current: list[str] = []
    escaped = False
    for char in text:
        if escaped:
            current.append(char)
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "|":
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    if escaped:
        current.append("\\")
    cells.append("".join(current).strip())
    return cells


def is_separator_row(cells: list[str]) -> bool:
    """Tunnista taulukon erotinrivi."""
    return bool(cells) and all(
        re.fullmatch(r":?-{3,}:?", cell.strip()) for cell in cells
    )


def normalize_header(value: str) -> str:
    """Normalisoi taulukon otsikkosolu."""
    return re.sub(r"\s+", " ", value).strip().lower()


def iter_task_tables(text: str):
    """Selaa TODO-tekstin taulukot ja palauta tehtävätaulukot."""
    lines = text.splitlines()
    heading = ""
    index = 0

    while index < len(lines):
        line = lines[index].strip()

        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            index += 1
            continue

        if line.startswith("|") and index + 1 < len(lines):
            header_cells = split_table_row(line)
            separator_cells = split_table_row(lines[index + 1].strip())
            if is_separator_row(separator_cells):
                headers = [normalize_header(cell) for cell in header_cells]
                if "id" in headers and "tila" in headers:
                    rows: list[list[str]] = []
                    index += 2
                    while index < len(lines) and lines[index].strip().startswith("|"):
                        row_cells = split_table_row(lines[index].strip())
                        if not is_separator_row(row_cells):
                            rows.append(row_cells)
                        index += 1
                    yield headers, rows, heading
                    continue

        index += 1


def task_cell(headers: list[str], row: list[str], name: str) -> str:
    """Hae tehtävätaulukon solu otsikon perusteella."""
    if name not in headers:
        return ""
    index = headers.index(name)
    return row[index].strip() if index < len(row) else ""


def parse_dependencies(raw: str) -> tuple[list[str], list[str]]:
    """Erottele TODO-tunnukset ja ulkoiset riippuvuudet."""
    internal: list[str] = []
    external: list[str] = []
    for part in re.split(r"[,;]", raw):
        token = part.strip().strip("`").strip()
        if not token or token in {"–", "-", "—"}:
            continue
        if TASK_ID_RE.fullmatch(token):
            internal.append(token)
        else:
            external.append(token)
    return internal, external


def parse_metadata(text: str) -> tuple[str | None, str | None, str | None]:
    """Lue TODO-sivun versio, päiväys ja tila."""
    values: dict[str, str | None] = {}
    for label, key in (("Versio", "version"), ("Päiväys", "date"), ("Tila", "state")):
        match = re.search(
            rf"^\*\*{re.escape(label)}:\*\*\s*(.+?)\s*$",
            text,
            flags=re.MULTILINE,
        )
        values[key] = match.group(1).strip() if match else None
    return values["version"], values["date"], values["state"]


def load_todo(path: Path, label: str) -> Todo:
    """Lue yksi TODO-tiedosto ja validoi sen tehtävät."""
    text = read_text(path)
    tasks: list[Task] = []
    stages: list[str] = []
    seen: set[str] = set()

    for headers, rows, heading in iter_task_tables(text):
        for row in rows:
            task_id = task_cell(headers, row, "id").strip("`").strip()
            if not task_id or task_id in {"–", "-"}:
                continue

            title = task_cell(headers, row, "tehtävä")
            if not title:
                raise ValueError(f"Tehtävältä {task_id!r} puuttuu otsikko: {path}")

            status = task_cell(headers, row, "tila").strip("`").strip()
            if status not in TASK_STATUSES:
                allowed = ", ".join(TASK_STATUSES)
                raise ValueError(
                    f"Tuntematon tila {status!r} tehtävässä {task_id}: {path} (sallitut: {allowed})"
                )

            stage = task_cell(headers, row, "vaihe").strip("`").strip()
            if not stage or stage in {"–", "-"}:
                stage = heading or "Muut"

            priority = task_cell(headers, row, "prio").strip("`").strip() or None
            depends_raw = task_cell(headers, row, "riippuu")
            dependencies, external = parse_dependencies(depends_raw)

            if task_id in seen:
                raise ValueError(f"Tehtävä {task_id} esiintyy kahdesti: {path}")
            seen.add(task_id)

            if stage not in stages:
                stages.append(stage)

            tasks.append(
                Task(
                    task_id=task_id,
                    title=title,
                    status=status,
                    stage=stage,
                    priority=priority,
                    depends_raw=depends_raw,
                    updated=task_cell(headers, row, "päivitetty") or None,
                    done_when=task_cell(headers, row, "valmis kun") or None,
                    dependencies=dependencies,
                    external_dependencies=external,
                )
            )

    if not tasks:
        raise ValueError(f"TODOsta ei löytynyt tehtävätaulua: {path}")

    for task in tasks:
        for dependency in task.dependencies:
            if dependency == task.task_id:
                raise ValueError(f"Tehtävä {task.task_id} riippuu itsestään: {path}")
            if dependency not in seen:
                raise ValueError(
                    f"Tehtävän {task.task_id} riippuvuutta {dependency} ei löytynyt: {path}"
                )

    version, date_value, state = parse_metadata(text)
    return Todo(
        label=label,
        path=path,
        version=version,
        date=date_value,
        state=state,
        tasks=tasks,
        stages=stages,
    )


def load_courses(root: Path) -> list[Course]:
    """Lue kurssien metadata ja TODOt."""
    courses_root = root / COURSES_DIR
    if not courses_root.is_dir():
        raise ValueError(f"Kurssikansiota ei löytynyt: {courses_root}")

    course_dirs = sorted(
        (
            path
            for path in courses_root.iterdir()
            if path.is_dir() and not path.name.startswith(".")
        ),
        key=lambda path: path.name,
    )

    courses: list[Course] = []
    for course_dir in course_dirs:
        metadata_path = course_dir / "tuotanto.json"
        if not metadata_path.is_file():
            raise ValueError(f"Kurssikansiosta puuttuu tuotanto.json: {course_dir}")

        metadata = read_json(metadata_path)
        course_id = require_text(metadata, "course_id", str(metadata_path))
        if course_id != course_dir.name:
            raise ValueError(
                f"Kansion nimi {course_dir.name!r} ja tiedoston course_id {course_id!r} eroavat: {metadata_path}"
            )

        title = require_text(metadata, "title", str(metadata_path))
        status = require_text(metadata, "status", str(metadata_path))
        if status not in COURSE_STATUSES:
            allowed = ", ".join(sorted(COURSE_STATUSES))
            raise ValueError(
                f"Tuntematon kurssin tila {status!r}: {metadata_path} (sallitut: {allowed})"
            )

        todo_path = root / PUBLIC_COURSES_DIR / course_id / "todo.md"
        todo = load_todo(todo_path, title)
        public_index = (root / PUBLIC_COURSES_DIR / course_id / "index.md").is_file()

        courses.append(
            Course(
                course_id=course_id,
                title=title,
                status=status,
                public_index=public_index,
                todo=todo,
            )
        )

    return courses


def count_statuses(tasks: list[Task]) -> dict[str, int]:
    """Laske tehtävät tiloittain."""
    counts = Counter(task.status for task in tasks)
    return {status: counts.get(status, 0) for status in TASK_STATUSES}


def percent(done: int, total: int) -> int:
    """Laske valmiusaste pyöristettynä."""
    if total <= 0:
        return 0
    return int(round(done * 100 / total))


def is_backlog_stage(stage: str) -> bool:
    """Tunnista v1.1-backlogin vaihe."""
    lowered = stage.lower()
    return "v1.1" in lowered or "backlog" in lowered


def mvp_tasks(tasks: list[Task]) -> list[Task]:
    """Suodata MVP:n tehtävät ilman v1.1-backlogia."""
    return [task for task in tasks if not is_backlog_stage(task.stage)]


def next_task(tasks: list[Task]) -> Task | None:
    """Valitse seuraava tehtävä: työn alla oleva tai ensimmäinen valmis aloittaa."""
    statuses = {task.task_id: task.status for task in tasks}

    doing = [task for task in tasks if task.status == "doing"]
    if doing:
        return doing[0]

    ready = [
        task
        for task in tasks
        if task.status == "todo"
        and not task.external_dependencies
        and all(statuses.get(dependency) == "done" for dependency in task.dependencies)
    ]
    ready_mvp = [task for task in ready if not is_backlog_stage(task.stage)]
    if ready_mvp:
        return ready_mvp[0]
    if ready:
        return ready[0]
    return None


def dependency_text(task: Task, statuses: dict[str, str]) -> str:
    """Muodosta ihmisluettava riippuvuuskuvaus."""
    parts: list[str] = []
    for dependency in task.dependencies:
        state = TASK_STATUS_LABELS.get(statuses[dependency], statuses[dependency])
        parts.append(f"{dependency} ({state})")
    for external in task.external_dependencies:
        parts.append(f"{external} (ulkoinen)")
    return ", ".join(parts) if parts else "–"


def collect_blockers(todos: list[Todo]) -> list[tuple[str, Task, str]]:
    """Kerää estetyt tehtävät ja ulkoisiin riippuvuuksiin nojaavat tehtävät."""
    rows: list[tuple[str, Task, str]] = []
    seen: set[tuple[str, str, str]] = set()

    for todo in todos:
        statuses = {task.task_id: task.status for task in todo.tasks}
        for task in todo.tasks:
            if task.status == "done":
                continue

            reasons: list[str] = []
            if task.status == "blocked":
                reasons.append("merkitty estetyksi")
            for external in task.external_dependencies:
                reasons.append(f"ulkoinen riippuvuus: {external}")
            for dependency in task.dependencies:
                if statuses[dependency] == "blocked":
                    reasons.append(f"riippuvuus {dependency} on estetty")

            for reason in reasons:
                key = (todo.label, task.task_id, reason)
                if key in seen:
                    continue
                seen.add(key)
                rows.append((todo.label, task, reason))

    return rows


def collect_reviews(todos: list[Todo]) -> list[tuple[str, Task]]:
    """Kerää tarkistusta odottavat tehtävät."""
    return [
        (todo.label, task)
        for todo in todos
        for task in todo.tasks
        if task.status == "review"
    ]


def stage_rows(main_todo: Todo) -> list[tuple[str, int, int, int, int, int]]:
    """Laske pää-TODO:n vaihekohtaiset luvut."""
    rows: list[tuple[str, int, int, int, int, int]] = []
    for stage in main_todo.stages:
        tasks = [task for task in main_todo.tasks if task.stage == stage]
        counts = count_statuses(tasks)
        rows.append(
            (
                stage,
                len(tasks),
                counts["done"],
                counts["doing"],
                counts["todo"],
                percent(counts["done"], len(tasks)),
            )
        )
    return rows


def render_dashboard(main_todo: Todo, courses: list[Course]) -> str:
    """Muodosta dashboardin Markdown-sisältö."""
    all_tasks = main_todo.tasks + [
        task for course in courses for task in course.todo.tasks
    ]
    counts = count_statuses(all_tasks)
    total = len(all_tasks)
    done = counts["done"]

    all_mvp = mvp_tasks(all_tasks)
    mvp_counts = count_statuses(all_mvp)
    mvp_total = len(all_mvp)
    mvp_done = mvp_counts["done"]

    main_statuses = {task.task_id: task.status for task in main_todo.tasks}
    main_next = next_task(main_todo.tasks)

    lines = [
        "# Kurssituotannon tila",
        "",
        "Tämä sivu kokoaa pää-TODO:n ja kurssien TODOt. Sivu generoidaan `todo.md`- ja `docs/kurssit/<id>/todo.md`-tiedostoista työkalulla `koosta_todo.py`.",
        "",
        '!!! warning "Generoitu sivu"',
        "    Älä muokkaa tätä sivua käsin. Päivitä TODO-tiedostot ja aja `koosta_todo.py` uudelleen.",
        "",
        "## Yhteenveto",
        "",
        "| Kohde | Arvo |",
        "| :--- | ---: |",
        f"| Tehtäviä yhteensä | {total} |",
        f"| Valmiit | {done} |",
        f"| Työn alla | {counts['doing']} |",
        f"| Tarkistuksessa | {counts['review']} |",
        f"| Estetty | {counts['blocked']} |",
        f"| Aloittamatta | {counts['todo']} |",
        f"| Valmiusaste | {percent(done, total)} % |",
        f"| MVP-valmius | {percent(mvp_done, mvp_total)} % ({mvp_done}/{mvp_total}) |",
        "",
        (
            "Pää-TODO: `todo.md`"
            f" (versio {escape_markdown(main_todo.version)}, päiväys {escape_markdown(main_todo.date)})."
            f" Projektin tila: {escape_markdown(main_todo.state)}."
        ),
        "",
        "## Pää-TODO:n vaiheet",
        "",
        "| Vaihe | Tehtäviä | Valmiit | Työn alla | Aloittamatta | Valmius |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
    ]

    for stage, stage_total, stage_done, stage_doing, stage_todo, stage_percent in stage_rows(
        main_todo
    ):
        lines.append(
            f"| {escape_markdown(stage)} | {stage_total} | {stage_done} "
            f"| {stage_doing} | {stage_todo} | {stage_percent} % |"
        )

    lines.extend(["", "## Seuraava tehtävä", ""])

    if main_next:
        dependencies = escape_markdown(dependency_text(main_next, main_statuses))
        priority = escape_markdown(main_next.priority or "–")
        lines.extend(
            [
                '!!! tip "Aloita tästä"',
                (
                    f"    **{escape_markdown(main_next.task_id)}** – {escape_markdown(main_next.title)}. "
                    f"Vaihe: {escape_markdown(main_next.stage)}. "
                    f"Prioriteetti: {priority}. "
                    f"Tila: `{escape_markdown(main_next.status)}`. "
                    f"Riippuu: {dependencies}."
                ),
            ]
        )
    else:
        lines.extend(
            [
                '!!! warning "Ei seuraavaa tehtävää"',
                "    Kaikki pää-TODO:n tehtävät ovat valmiita tai estettyjä. Tarkista estot.",
            ]
        )

    lines.extend(
        [
            "",
            "## Kurssit",
            "",
            "| Kurssi | Tila | Tehtäviä | Valmiit | Valmius | Seuraava tehtävä |",
            "| :--- | :--- | ---: | ---: | ---: | :--- |",
        ]
    )

    if courses:
        for course in courses:
            course_counts = count_statuses(course.todo.tasks)
            course_total = len(course.todo.tasks)
            course_done = course_counts["done"]
            title = escape_markdown(course.title)
            if course.public_index:
                title = f"[{title}](kurssit/{course.course_id}/index.md)"

            course_next = next_task(course.todo.tasks)
            if course_next:
                next_cell = (
                    f"[{escape_markdown(course_next.task_id)}]"
                    f"(kurssit/{course.course_id}/todo.md) – "
                    f"{escape_markdown(course_next.title)}"
                )
            else:
                next_cell = "–"

            lines.append(
                f"| {title} | `{escape_markdown(course.status)}` | {course_total} "
                f"| {course_done} | {percent(course_done, course_total)} % | {next_cell} |"
            )
    else:
        lines.append("| – | – | – | – | – | – |")

    lines.extend(
        [
            "",
            "## Estot",
            "",
        ]
    )

    blockers = collect_blockers([main_todo] + [course.todo for course in courses])
    if blockers:
        lines.extend(
            [
                "| Kohde | Tehtävä | Syy |",
                "| :--- | :--- | :--- |",
            ]
        )
        for label, task, reason in blockers:
            lines.append(
                f"| {escape_markdown(label)} | {escape_markdown(task.task_id)} "
                f"| {escape_markdown(reason)} |"
            )
    else:
        lines.append("Ei kirjattuja estoja.")

    lines.extend(
        [
            "",
            "## Tarkistusjono",
            "",
        ]
    )

    reviews = collect_reviews([main_todo] + [course.todo for course in courses])
    if reviews:
        lines.extend(
            [
                "| Kohde | Tehtävä | Päivitetty |",
                "| :--- | :--- | :--- |",
            ]
        )
        for label, task in reviews:
            lines.append(
                f"| {escape_markdown(label)} | {escape_markdown(task.task_id)} – "
                f"{escape_markdown(task.title)} | {escape_markdown(task.updated)} |"
            )
    else:
        lines.append("Ei tarkistusta odottavia tehtäviä.")

    lines.extend(
        [
            "",
            "## Tietolähteet",
            "",
            "- `todo.md` – pää-TODO",
        ]
    )
    for course in courses:
        lines.append(
            f"- `docs/kurssit/{course.course_id}/todo.md` – {escape_markdown(course.title)}"
        )

    lines.extend(
        [
            "",
            "## Päivittäminen",
            "",
            "Aja `py -3 tyokalut/koosta_todo.py` tai `/tila`. Älä muokkaa tätä sivua käsin.",
            "",
        ]
    )
    return "\n".join(lines)


def collect_outputs(root: Path) -> dict[Path, str]:
    """Kerää generoitavat tiedostot muistiin."""
    main_todo = load_todo(root / MAIN_TODO, "Pää-TODO")
    courses = load_courses(root)
    return {root / DASHBOARD_PATH: render_dashboard(main_todo, courses)}


def write_text_atomic(path: Path, content: str) -> None:
    """Kirjoita tiedosto atomisesti."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8", newline="\n")
    temporary.replace(path)


def read_existing(path: Path) -> str | None:
    """Lue olemassa oleva tiedosto tai palauta None."""
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"Tiedostoa ei voitu lukea: {path} ({exc})") from exc


def write_outputs(outputs: dict[Path, str], check: bool) -> list[Path]:
    """Kirjoita muuttuneet tiedostot tai kerää ne check-tilassa."""
    changed: list[Path] = []
    for path, content in outputs.items():
        if read_existing(path) == content:
            continue
        changed.append(path)
        if not check:
            write_text_atomic(path, content)
    return changed


def run(args: argparse.Namespace) -> tuple[Path, list[Path]]:
    """Suorita generointi ja palauta juuri sekä muuttuneet polut."""
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    outputs = collect_outputs(root)
    changed = write_outputs(outputs, args.check)
    return root, changed


def main(argv: list[str] | None = None) -> int:
    """Komentorivin pääohjelma."""
    try:
        args = parse_args(argv)
        root, changed = run(args)
    except ValueError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 1

    relative = [path.relative_to(root).as_posix() for path in changed]

    if args.check:
        if relative:
            print("Virhe: generoidut sivut ovat vanhentuneet:", file=sys.stderr)
            for item in relative:
                print(f"  - {item}", file=sys.stderr)
            print("Aja: py -3 tyokalut/koosta_todo.py", file=sys.stderr)
            return 1
        print("Generoidut sivut ovat ajan tasalla.")
        return 0

    if relative:
        print(f"Päivitetty {len(relative)} sivu:")
        for item in relative:
            print(f"  - {item}")
    else:
        print("Ei muutoksia.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
