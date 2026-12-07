#!/usr/bin/env python3
"""Generoi JSON Schemat app-repon Pydantic-malleista.

Skeeman ainoa totuuden lähde on app-repon ``backend/schemas.py``. Tämä
työkalu ei kirjoita toista skeemaa käsin: se lukee app-repon mallit ja
tuottaa niistä deterministiset JSON Schema -tiedostot ``skeemat/``-kansioon.

Tiedostot:

- ``course.schema.json`` – ``CourseManifest``
- ``module.schema.json`` – ``ModuleInfo``
- ``lesson-reference.schema.json`` – ``LessonReference``
- ``lesson-detail.schema.json`` – ``LessonDetail``
- ``content-block.schema.json`` – ``ContentBlock``

Käyttö:
    py -3 tyokalut/sync_schema.py
    py -3 tyokalut/sync_schema.py --app-root ../00-Learning-platform-app
    py -3 tyokalut/sync_schema.py --check
    py -3 tyokalut/sync_schema.py --dry-run
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

TOOL_VERSION = "1.0"

SCHEMA_DIR = Path("skeemat")
VERSION_FILE = SCHEMA_DIR / "VERSION"
APP_SCHEMAS = Path("backend") / "schemas.py"
DEFAULT_APP_DIR_NAME = "00-Learning-platform-app"

MODEL_FILES = {
    "CourseManifest": "course.schema.json",
    "ModuleInfo": "module.schema.json",
    "LessonReference": "lesson-reference.schema.json",
    "LessonDetail": "lesson-detail.schema.json",
    "ContentBlock": "content-block.schema.json",
}

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Lue komentoriviparametrit."""
    parser = argparse.ArgumentParser(
        description="Generoi JSON Schemat app-repon Pydantic-malleista.",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Hub-repon juurikansio (oletus: skriptin yläkansio)",
    )
    parser.add_argument(
        "--app-root",
        default=None,
        help="App-repon juurikansio (oletus: sisarkansio tai APP_REPO_ROOT)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Älä kirjoita; epäonnistu, jos skeemat ovat vanhentuneet",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Näytä muutokset ilman kirjoituksia",
    )
    return parser.parse_args(argv)


def resolve_paths(args: argparse.Namespace) -> tuple[Path, Path]:
    """Ratkaise hub- ja app-repon juuret."""
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent

    if args.app_root:
        app_root = Path(args.app_root).resolve()
    elif os.environ.get("APP_REPO_ROOT"):
        app_root = Path(os.environ["APP_REPO_ROOT"]).resolve()
    else:
        app_root = root.parent / DEFAULT_APP_DIR_NAME

    return root, app_root


def load_app_schemas(app_root: Path) -> ModuleType:
    """Lue app-repon schemas.py ilman globaalia asennusta."""
    schema_path = app_root / APP_SCHEMAS
    if not schema_path.is_file():
        raise ValueError(
            f"App-repon skeemaa ei löytynyt: {schema_path}. Anna --app-root tai aseta APP_REPO_ROOT."
        )

    spec = importlib.util.spec_from_file_location("hub_app_schemas", schema_path)
    if spec is None or spec.loader is None:
        raise ValueError(f"App-repon skeemaa ei voitu ladata: {schema_path}")

    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except ImportError as exc:
        raise ValueError(
            f"App-repon skeeman lataus vaatii Pydanticin: {exc}. Asenna se: pip install pydantic"
        ) from exc
    except Exception as exc:  # pragma: no cover - app-repon muut virheet
        raise ValueError(f"App-repon skeeman lataus epäonnistui: {exc}") from exc
    return module


def select_models(module: ModuleType) -> dict[str, Any]:
    """Hae viisi kanonista mallia app-repon moduulista."""
    models: dict[str, Any] = {}
    for name in MODEL_FILES:
        model = getattr(module, name, None)
        if model is None or not isinstance(model, type):
            raise ValueError(f"App-repon skeemasta puuttuu malli {name}.")
        models[name] = model
    return models


def build_schema(model: Any) -> dict:
    """Muodosta JSON Schema yhdestä Pydantic-mallista."""
    if hasattr(model, "model_json_schema"):
        schema = model.model_json_schema()
    elif hasattr(model, "schema"):
        schema = model.schema()
    else:
        raise ValueError(f"Malli {model.__name__} ei ole Pydantic-malli.")

    if not isinstance(schema, dict):
        raise ValueError(f"Mallin {model.__name__} skeema ei ole JSON-objekti.")

    # Pydantic lisää otsikon itse. Varmistetaan se silti deterministisesti.
    schema = dict(schema)
    schema["title"] = model.__name__
    return schema


def render_schema(schema: dict) -> str:
    """Muodosta deterministinen JSON-teksti."""
    return json.dumps(schema, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def collect_outputs(root: Path, app_root: Path) -> dict[Path, str]:
    """Kerää kaikki generoitavat skeematiedostot."""
    module = load_app_schemas(app_root)
    models = select_models(module)
    return {
        root / SCHEMA_DIR / filename: render_schema(build_schema(models[name]))
        for name, filename in MODEL_FILES.items()
    }


def app_commit(app_root: Path) -> str | None:
    """Lue app-repon commit lyhyenä, jos git on käytettävissä."""
    try:
        result = subprocess.run(
            ["git", "-C", str(app_root), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError:
        return None
    commit = result.stdout.strip()
    return commit if result.returncode == 0 and commit else None


def file_sha256(text: str) -> str:
    """Laske tekstin SHA-256 lyhyenä."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def read_existing(path: Path) -> str | None:
    """Lue olemassa oleva tiedosto tai palauta None."""
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"Tiedostoa ei voitu lukea: {path} ({exc})") from exc


def check_version(root: Path) -> str:
    """Tarkista skeemaversion muoto."""
    version_path = root / VERSION_FILE
    if not version_path.is_file():
        return "0.1.0"
    try:
        version = version_path.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise ValueError(f"Version tiedostoa ei voitu lukea: {version_path} ({exc})") from exc
    if not VERSION_RE.match(version):
        raise ValueError(f"Skeemaversion pitää olla muodossa major.minor.patch: {version!r}")
    return version


def write_text_atomic(path: Path, content: str) -> None:
    """Kirjoita tiedosto atomisesti."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8", newline="\n")
    temporary.replace(path)


def write_outputs(outputs: dict[Path, str], check: bool, dry_run: bool) -> list[Path]:
    """Kirjoita muuttuneet skeemat tai kerää ne check-tilassa."""
    changed: list[Path] = []
    for path, content in sorted(outputs.items(), key=lambda item: item[0].as_posix()):
        existing = read_existing(path)
        if existing == content:
            continue
        changed.append(path)
        if not check and not dry_run:
            write_text_atomic(path, content)
    return changed


def run(args: argparse.Namespace) -> tuple[Path, Path, str, list[Path]]:
    """Suorita generointi ja palauta tiedot raporttia varten."""
    root, app_root = resolve_paths(args)
    version = check_version(root)
    outputs = collect_outputs(root, app_root)
    changed = write_outputs(outputs, args.check, args.dry_run)
    return root, app_root, version, changed


def print_report(
    root: Path,
    app_root: Path,
    version: str,
    changed: list[Path],
    check: bool,
    dry_run: bool,
) -> int:
    """Tulosta tulos ja palauta vientikoodi."""
    commit = app_commit(app_root)
    source = f"app-repo {commit}" if commit else "app-repo"
    print(f"Skeemat: {source}, versio {version}")

    relative = [path.relative_to(root).as_posix() for path in changed]

    if check:
        if relative:
            print("Virhe: skeemat ovat vanhentuneet:", file=sys.stderr)
            for item in relative:
                print(f"  - {item}", file=sys.stderr)
            print("Aja: py -3 tyokalut/sync_schema.py", file=sys.stderr)
            return 1
        print("Skeemat ovat ajan tasalla.")
        return 0

    if dry_run:
        if relative:
            print(f"DRY RUN – päivitettäisiin {len(relative)} tiedostoa:")
            for item in relative:
                print(f"  - {item}")
        else:
            print("DRY RUN – ei muutoksia.")
        return 0

    if relative:
        print(f"Päivitetty {len(relative)} tiedostoa:")
        for item in relative:
            print(f"  - {item}")
    else:
        print("Ei muutoksia.")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Komentorivin pääohjelma."""
    try:
        args = parse_args(argv)
        root, app_root, version, changed = run(args)
    except ValueError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Virhe: {exc}", file=sys.stderr)
        return 2

    return print_report(
        root,
        app_root,
        version,
        changed,
        args.check,
        args.dry_run,
    )


if __name__ == "__main__":
    raise SystemExit(main())
