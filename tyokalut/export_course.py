#!/usr/bin/env python3
"""Vie hyväksytyn kurssin JSONin app-repoon.

Työkalu lukee kurssin ``tuotanto.json``-metadatan ja hubin
``sisalto/``-kansion. Se tarkistaa, että kurssi on hyväksytty ja että
JSON on validi, kopioi tiedostot app-repon
``content-modules/<kurssi>/``-kansioon ja kirjoittaa
``vienti/export.json``-raportin.

Työkalu ei muokkaa app-repon sisältöä käsin kirjoittamalla: se peilaa
hubin generoidut JSONit sellaisenaan. Vanhentuneet ``.json``-tiedostot
kohdekansiosta poistetaan, jotta app-repon sisältö vastaa hubia.

Käyttö:
    py -3 tyokalut/export_course.py --course fast-english-b1-c2 --app-root ..\\00-Learning-platform-app
    py -3 tyokalut/export_course.py --course fast-english-b1-c2 --app-root ..\\00-Learning-platform-app --dry-run
    py -3 tyokalut/export_course.py --course fast-english-b1-c2 --app-root ..\\00-Learning-platform-app --branch vie/fast-english-b1-c2
    py -3 tyokalut/export_course.py --course fast-english-b1-c2 --app-root ..\\00-Learning-platform-app --check
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Tuodaan validaattorin apurakenteet ja JSON-tarkistus, jotta vienti
# käyttää täsmälleen samoja sääntöjä kuin build- ja validate-työkalut.
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_course import (  # noqa: E402
    CONTENT_DIR,
    Course,
    Report,
    check_course_approval,
    is_within,
    load_course,
    non_empty_text,
    read_json_file,
    relative,
    validate_json,
)

TOOL_VERSION = "1.0"

EXPORT_DIR = Path("vienti")
EXPORT_FILE = "export.json"
BUILD_REPORT = Path("validointi") / "build.json"
DEFAULT_CONTENT_PATH = "content-modules"
APPROVED = "hyväksytty"
BRANCH_RE = re.compile(r"^[A-Za-z0-9._/-]+$")
DATE_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Lue komentoriviparametrit."""
    parser = argparse.ArgumentParser(
        description="Vie hyväksytyn kurssin JSON app-repoon ja kirjoita vientiraportti.",
    )
    parser.add_argument(
        "--course",
        required=True,
        dest="course_id",
        help="Kurssin tunnus, esim. fast-english-b1-c2",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Hub-repon juurikansio (oletus: skriptin yläkansio)",
    )
    parser.add_argument(
        "--app-root",
        default=None,
        dest="app_root",
        help="App-repon paikallinen juurikansio (oletus: LEARNING_PLATFORM_APP_ROOT tai ../00-Learning-platform-app)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Älä kirjoita; epäonnistu, jos app-repo tai vientiraportti on vanhentunut",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        dest="dry_run",
        help="Näytä muutokset ilman kirjoituksia",
    )
    parser.add_argument(
        "--branch",
        default=None,
        help="Luo ja vaihda app-repon branchiin sekä committoi vienti",
    )
    parser.add_argument(
        "--push",
        action="store_true",
        help="Pushaa vientibranchi app-repon remoteen (vaatii --branch)",
    )
    parser.add_argument(
        "--pr",
        action="store_true",
        help="Avaa pull request gh-työkalulla (vaatii --branch ja toimivan gh-kirjautumisen)",
    )
    parser.add_argument(
        "--base",
        default="main",
        help="Pull requestin kohdebranch (oletus: main)",
    )
    parser.add_argument(
        "--exported-at",
        default=None,
        dest="exported_at",
        help="Vientiaika muodossa YYYY-MM-DDTHH:MM:SSZ (oletus: nykyhetki)",
    )
    return parser.parse_args(argv)


# --- YLEISET APUTOIMINNOT ---


def render_json(data: Any) -> str:
    """Muodosta deterministinen JSON-teksti."""
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def read_bytes(path: Path) -> bytes:
    """Lue tiedoston tavut ja anna selkeä virhe."""
    try:
        return path.read_bytes()
    except OSError as exc:
        raise ValueError(f"Tiedostoa ei voitu lukea: {path} ({exc})") from exc


def write_bytes_atomic(path: Path, content: bytes) -> None:
    """Kirjoita tiedosto atomisesti."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(content)
    temporary.replace(path)


def read_existing_bytes(path: Path) -> bytes | None:
    """Lue olemassa oleva tiedosto tai palauta None."""
    if not path.is_file():
        return None
    return read_bytes(path)


def timestamp(value: str | None) -> str:
    """Palauta vientiaika annetussa muodossa tai nykyhetkenä."""
    if value is None:
        return datetime.now(timezone.utc).strftime(DATE_FORMAT)
    if not re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", value):
        raise ValueError("Vientiajan pitää olla muotoa YYYY-MM-DDTHH:MM:SSZ.")
    return value


# --- APP-REPON ASETUKSET ---


def app_root_path(args: argparse.Namespace, root: Path) -> Path:
    """Päätä app-repon juurikansio."""
    if args.app_root:
        path = Path(args.app_root)
    else:
        configured = os.environ.get("LEARNING_PLATFORM_APP_ROOT")
        path = Path(configured) if configured else root.parent / "00-Learning-platform-app"
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    return path


def app_settings(course: Course, report: Report) -> tuple[str, str | None]:
    """Lue app-repon repo ja kohdepolku kurssimetadatasta."""
    rel_metadata = relative(course.root, course.prod_dir / "tuotanto.json")
    raw = course.metadata.get("app")
    content_path = None
    repo = None
    if isinstance(raw, dict):
        content_path = non_empty_text(raw.get("content_path"))
        repo = non_empty_text(raw.get("repo"))

    if content_path is None:
        content_path = f"{DEFAULT_CONTENT_PATH}/{course.course_id}"
    content_path = content_path.replace("\\", "/").strip("/")
    parts = Path(content_path).parts
    if not parts or Path(content_path).is_absolute() or ".." in parts:
        report.add(
            "esto",
            "app",
            f"App-repon kohdepolku {content_path!r} ei ole turvallinen.",
            rel_metadata,
        )
        content_path = f"{DEFAULT_CONTENT_PATH}/{course.course_id}"
    return content_path, repo


# --- TIEDOSTOJOUKOT ---


def collect_source_files(content_dir: Path) -> dict[str, Path]:
    """Kerää hubin sisalto-kansion tiedostot suhteellisina polkuina."""
    if not content_dir.is_dir():
        raise ValueError(f"Sisältökansiota ei löytynyt: {content_dir}")
    files: dict[str, Path] = {}
    for path in sorted(content_dir.rglob("*")):
        if path.is_file():
            files[path.relative_to(content_dir).as_posix()] = path
    return files


def collect_destination_json(destination: Path) -> dict[str, Path]:
    """Kerää app-repon kohdekansion JSON-tiedostot."""
    files: dict[str, Path] = {}
    if not destination.is_dir():
        return files
    for path in sorted(destination.rglob("*.json")):
        if path.is_file():
            files[path.relative_to(destination).as_posix()] = path
    return files


# --- GIT ---


def git_run(
    repo: Path,
    *args: str,
    check: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Aja git-komento app- tai hub-repossa."""
    command = ["git", "-C", str(repo), *args]
    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def git_head(repo: Path) -> str | None:
    """Palauta git-repon HEAD-tiiviste tai None."""
    if not (repo / ".git").exists():
        return None
    result = git_run(repo, "rev-parse", "HEAD")
    if result.returncode != 0:
        return None
    value = result.stdout.strip()
    return value or None


def git_is_repo(repo: Path) -> bool:
    """Onko kansio git-repo."""
    result = git_run(repo, "rev-parse", "--is-inside-work-tree")
    return result.returncode == 0 and result.stdout.strip() == "true"


def git_current_branch(repo: Path) -> str | None:
    """Palauta nykyinen branch."""
    result = git_run(repo, "rev-parse", "--abbrev-ref", "HEAD")
    if result.returncode != 0:
        return None
    value = result.stdout.strip()
    return value or None


def branch_and_commit(
    app_root: Path,
    content_path: str,
    branch: str,
    course: Course,
    source_commit: str | None,
) -> tuple[str | None, str]:
    """Luo branchin, committoi viennin ja palauta uusi HEAD."""
    if not BRANCH_RE.match(branch):
        raise ValueError(f"Virheellinen branch-nimi: {branch!r}")
    if not git_is_repo(app_root):
        raise ValueError(f"App-repo ei ole git-repo: {app_root}")

    current = git_current_branch(app_root)
    if current != branch:
        created = git_run(app_root, "switch", "-c", branch)
        if created.returncode != 0:
            switched = git_run(app_root, "switch", branch)
            if switched.returncode != 0:
                message = (created.stderr or switched.stderr).strip()
                raise ValueError(f"Branchiin {branch!r} ei voitu vaihtaa: {message}")

    added = git_run(app_root, "add", "--", content_path)
    if added.returncode != 0:
        raise ValueError(f"App-repon tiedostoja ei voitu lisätä: {added.stderr.strip()}")

    staged = git_run(app_root, "diff", "--cached", "--quiet")
    if staged.returncode == 0:
        return git_head(app_root), "Ei committoitavia muutoksia."

    subject = f"Vie kurssi {course.course_id} ({course.metadata.get('version', '?')})"
    body = (
        f"Lähde: hub {source_commit or 'tuntematon'}.\n"
        f"Generoitu työkalulla export_course.py. Älä muokkaa content-modules-kansiota käsin."
    )
    committed = git_run(app_root, "commit", "-m", subject, "-m", body)
    if committed.returncode != 0:
        raise ValueError(f"App-repon committointi epäonnistui: {committed.stderr.strip()}")
    return git_head(app_root), committed.stdout.strip().splitlines()[0] if committed.stdout else ""


def push_branch(app_root: Path, branch: str) -> None:
    """Pushaa branchin app-repon remoteen."""
    result = git_run(app_root, "push", "-u", "origin", branch)
    if result.returncode != 0:
        raise ValueError(f"Branchin {branch!r} push epäonnistui: {result.stderr.strip()}")


def open_pull_request(
    app_root: Path,
    branch: str,
    base: str,
    repo: str | None,
    course: Course,
    source_commit: str | None,
) -> int:
    """Avaa pull request gh-työkalulla tai tulosta ohjeet."""
    gh = shutil.which("gh")
    title = f"Vie kurssi {course.course_id} ({course.metadata.get('version', '?')})"
    body = (
        f"Hub: {course.course_id}\n"
        f"Lähdecommit: {source_commit or 'tuntematon'}\n\n"
        "Kurssin JSON on generoitu hubissa. Älä muokkaa content-modules-kansiota käsin."
    )
    command = ["gh", "pr", "create", "--base", base, "--head", branch, "--title", title, "--body", body]
    if repo:
        command.extend(["--repo", repo])

    if gh is None:
        print("gh-työkalua ei löytynyt. Aja pull request käsin:")
        print("  " + " ".join(command))
        return 1

    result = subprocess.run(
        command,
        cwd=str(app_root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        print("Pull requestin avaaminen epäonnistui.", file=sys.stderr)
        if result.stderr.strip():
            print(result.stderr.strip(), file=sys.stderr)
        print("Aja komento käsin:", file=sys.stderr)
        print("  " + " ".join(command), file=sys.stderr)
        return 1
    print(result.stdout.strip())
    return 0


# --- RAPORTTI ---


def load_build_report(course: Course) -> dict:
    """Lue build-kooste, jos se on olemassa."""
    path = course.prod_dir / BUILD_REPORT
    if not path.is_file():
        return {}
    data = read_json_file(path)
    return data if isinstance(data, dict) else {}


def build_export_report(
    course: Course,
    content_path: str,
    repo: str | None,
    source_commit: str | None,
    app_commit: str | None,
    exported_at: str,
    files: list[str],
) -> dict:
    """Muodosta vientiraportin sisältö."""
    build = load_build_report(course)
    metadata = course.metadata
    return {
        "course_id": course.course_id,
        "version": non_empty_text(metadata.get("version")),
        "schema_version": non_empty_text(metadata.get("schema_version")),
        "source_commit": source_commit,
        "exported_at": exported_at,
        "approved_by": non_empty_text(metadata.get("approved_by")),
        "app_repo": repo,
        "app_repo_commit": app_commit,
        "app_content_path": content_path,
        "languages": list(course.languages),
        "module_count": build.get("module_count"),
        "lesson_count": build.get("lesson_count"),
        "files": files,
    }


def stable_report(data: dict) -> dict:
    """Palauta vientiraportin vertailukelpoinen osa ilman aikaleimoja."""
    keys = (
        "course_id",
        "version",
        "schema_version",
        "approved_by",
        "app_repo",
        "app_content_path",
        "languages",
        "module_count",
        "lesson_count",
        "files",
    )
    return {key: data.get(key) for key in keys}


# --- RAPORTOINTI ---


def print_findings(report: Report) -> None:
    """Tulosta validoinnin löydökset."""
    findings = report.sorted_findings()
    if not findings:
        return
    for finding in findings:
        print(finding.format())
    print("")


def print_plan(
    course: Course,
    content_path: str,
    to_write: list[str],
    to_delete: list[str],
    report_changed: bool,
) -> None:
    """Tulosta vientisuunnitelma."""
    print(f"Kurssi: {course.course_id}")
    print(f"Kohde: {content_path}")
    if not to_write and not to_delete and not report_changed:
        print("Ei muutoksia.")
        return
    if to_write:
        print(f"Kirjoitetaan {len(to_write)} tiedostoa:")
        for item in to_write:
            print(f"  - {item}")
    if to_delete:
        print(f"Poistetaan {len(to_delete)} vanhentunutta tiedostoa:")
        for item in to_delete:
            print(f"  - {item}")
    if report_changed:
        print(f"Päivitetään vientiraportti: {EXPORT_DIR.as_posix()}/{EXPORT_FILE}")


def print_next_steps(
    content_path: str,
    branch: str | None,
    pushed: bool,
    base: str,
    repo: str | None,
) -> None:
    """Tulosta ohjeet vientiin ja pull requestiin."""
    print("")
    if branch:
        print(f"Vientibranch: {branch}")
    else:
        print("Seuraavaksi app-repossa:")
        print(f"  git switch -c vie/<kurssi>")
        print(f"  git add -- {content_path}")
        print(f"  git commit -m \"Vie kurssi\"")
    if not pushed:
        print("  git push -u origin <branch>")
    print("  gh pr create --base " + base + " --title \"Vie kurssi\" --body \"...\"")
    if repo:
        print(f"  # repo: {repo}")


def run(args: argparse.Namespace) -> int:
    """Suorita vienti."""
    root = Path(args.root).resolve() if args.root else SCRIPT_DIR.parent
    course = load_course(root, args.course_id)
    app_root = app_root_path(args, root)
    if not app_root.is_dir():
        raise ValueError(f"App-repon juurikansiota ei löytynyt: {app_root}")

    report = Report()
    check_course_approval(course, report)
    content_path, repo = app_settings(course, report)

    rel_metadata = relative(course.root, course.prod_dir / "tuotanto.json")
    for key in ("version", "schema_version"):
        if non_empty_text(course.metadata.get(key)) is None:
            report.add("esto", "metadata", f"Kenttä {key!r} puuttuu tai on tyhjä.", rel_metadata)

    destination = app_root / content_path
    if not is_within(destination, app_root):
        report.add(
            "esto",
            "app",
            f"Kohdepolku {content_path!r} osoittaa app-repon ulkopuolelle.",
            rel_metadata,
        )

    content_dir = course.prod_dir / CONTENT_DIR
    manifest_path = content_dir / "course.json"
    if not manifest_path.is_file():
        raise ValueError(
            f"Kurssin course.json puuttuu: {manifest_path}. Aja ensin build_course_json.py."
        )

    validate_json(course, report)
    if report.count("esto") or report.count("virhe"):
        print_findings(report)
        print(
            f"Yhteenveto: esto {report.count('esto')}, virhe {report.count('virhe')}, "
            f"varoitus {report.count('varoitus')}"
        )
        print("Vientiä ei tehty.")
        return 1

    source = collect_source_files(content_dir)
    if "course.json" not in source:
        raise ValueError("Sisältökansiosta puuttuu course.json.")

    destination_json = collect_destination_json(destination)
    to_write = [
        item
        for item, path in sorted(source.items())
        if read_existing_bytes(destination / item) != read_bytes(path)
    ]
    to_delete = sorted(item for item in destination_json if item not in source)

    export_path = course.prod_dir / EXPORT_DIR / EXPORT_FILE
    source_commit = git_head(root)
    app_commit = git_head(app_root)
    exported_at = timestamp(args.exported_at)
    report_data = build_export_report(
        course,
        content_path,
        repo,
        source_commit,
        app_commit,
        exported_at,
        sorted(source),
    )

    existing_report = None
    if export_path.is_file():
        try:
            existing_report = read_json_file(export_path)
        except ValueError:
            existing_report = None
    report_changed = not isinstance(existing_report, dict) or (
        stable_report(existing_report) != stable_report(report_data)
    )

    if args.branch is None and (args.push or args.pr):
        raise ValueError("--push ja --pr vaativat --branch-parametrin.")

    print_findings(report)

    if args.check:
        problems: list[str] = []
        if to_write:
            problems.extend(f"päivitettävä: {item}" for item in to_write)
        if to_delete:
            problems.extend(f"poistettava: {item}" for item in to_delete)
        if report_changed:
            problems.append(f"päivitettävä: {EXPORT_DIR.as_posix()}/{EXPORT_FILE}")
        if problems:
            print("Virhe: vienti on vanhentunut.", file=sys.stderr)
            for item in problems:
                print(f"  - {item}", file=sys.stderr)
            print(
                "Aja: py -3 tyokalut/export_course.py --course <kurssi> --app-root <app-repo>",
                file=sys.stderr,
            )
            return 1
        print("Vienti on ajan tasalla.")
        return 0

    print_plan(course, content_path, to_write, to_delete, report_changed)

    if args.dry_run:
        print("DRY RUN – ei kirjoituksia.")
        return 0

    for item in to_write:
        write_bytes_atomic(destination / item, read_bytes(source[item]))
    for item in to_delete:
        (destination / item).unlink()

    branch = args.branch
    pushed = False
    committed_message = ""
    if branch:
        app_commit, committed_message = branch_and_commit(
            app_root, content_path, branch, course, source_commit
        )
        if committed_message:
            print(committed_message)
        if args.push or args.pr:
            push_branch(app_root, branch)
            pushed = True
            print(f"Pushattu branch {branch}.")
    elif git_is_repo(app_root):
        app_commit = git_head(app_root)

    final_report = build_export_report(
        course,
        content_path,
        repo,
        source_commit,
        app_commit,
        exported_at,
        sorted(source),
    )
    if report_changed or to_write or to_delete:
        write_bytes_atomic(export_path, render_json(final_report).encode("utf-8"))
        print(f"Kirjoitettu vientiraportti: {EXPORT_DIR.as_posix()}/{EXPORT_FILE}")

    if args.pr:
        return open_pull_request(
            app_root, branch, args.base, repo, course, source_commit
        )

    print_next_steps(content_path, branch, pushed, args.base, repo)
    return 0


def main(argv: list[str] | None = None) -> int:
    """Komentorivin pääohjelma."""
    try:
        args = parse_args(argv)
        return run(args)
    except ValueError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
