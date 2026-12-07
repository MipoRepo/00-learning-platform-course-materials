"""Round-trip-testi: app-JSON → hub-Markdown → app-JSON.

Testi ottaa app-repon nykyisen ``fast-english-b1-c2``-kurssin JSONin,
muuntaa sen hubin Markdown-luonnoksiksi, rakentaa JSONin uudelleen
``build_course_json.py``-työkalulla ja vertaa tulosta semanttisesti
alkuperäiseen.

Kielet testataan erikseen, koska app-repon nykyinen fi/en-sisältö ei ole
rakenteeltaan yhtenevä. Hubin kieliversiopariteetti on authoring-sääntö,
ei konvertterin ominaisuus; siksi konvertterin häviöttömyys testataan
kieli kerrallaan.

Semanttinen vertailu jättää pois johdetut kentät:

- ``estimated_hours`` lasketaan oppituntien minuuteista.
- ``files``-polut ovat tallennusmuoto, eivät sisältöä.
- lohkojen ``id``-tunnukset generoidaan uudelleen.

Testi ohitetaan, jos app-repoa ei ole saatavilla. CI voi checkoutata sen
ja asettaa ``LEARNING_PLATFORM_APP_ROOT``-ympäristömuuttujan.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "build_course_json.py"
COURSE = "fast-english-b1-c2"
SOURCE_ID = "SRC-0001"
TODAY = "2026-12-07"


def locate_app_root() -> Path:
    """Etsi app-repon juuri ympäristömuuttujasta tai sisaruskansiosta."""
    configured = os.environ.get("LEARNING_PLATFORM_APP_ROOT")
    if configured:
        path = Path(configured)
        if not path.is_absolute():
            path = Path.cwd() / path
        return path.resolve()
    hub_root = Path(__file__).resolve().parents[2]
    return hub_root.parent / "00-Learning-platform-app"


APP_ROOT = locate_app_root()
APP_COURSE_DIR = APP_ROOT / "content-modules" / COURSE
APP_AVAILABLE = (APP_COURSE_DIR / "course.json").is_file()


def norm_text(value: object) -> str:
    """Normalisoi tekstin välilyönnit semanttista vertailua varten."""
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())


def read_json(path: Path) -> dict:
    """Lue JSON-tiedosto."""
    return json.loads(path.read_text(encoding="utf-8"))


def render_front(data: dict) -> str:
    """Muodosta YAML-front matter turvallisesti JSON-merkkijonoilla."""
    lines = ["---"]
    for key, value in data.items():
        if isinstance(value, list):
            lines.append(f"{key}: [{', '.join(value)}]")
        elif isinstance(value, int):
            lines.append(f"{key}: {value}")
        else:
            lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def escape_cell(value: object) -> str:
    """Pakene taulukon solu."""
    return norm_text(value).replace("|", r"\|")


def blocks_to_markdown(blocks: list[dict]) -> str:
    """Muunna app-JSONin lohkot hubin Markdowniksi."""
    lines: list[str] = []
    for block in blocks:
        kind = block.get("type")
        if kind == "heading":
            level = block.get("level")
            if level not in (2, 3):
                raise ValueError(f"Tukematon otsikkotaso: {level!r}")
            lines.extend([f"{'#' * level} {norm_text(block.get('text'))}", ""])
        elif kind == "paragraph":
            lines.extend([norm_text(block.get("text")), ""])
        elif kind == "table":
            headers = [escape_cell(cell) for cell in block.get("headers", [])]
            rows = [[escape_cell(cell) for cell in row] for row in block.get("rows", [])]
            if not headers:
                raise ValueError("Taulukolta puuttuu otsikot.")
            lines.append("| " + " | ".join(headers) + " |")
            lines.append("| " + " | ".join(":---" for _ in headers) + " |")
            for row in rows:
                if len(row) != len(headers):
                    raise ValueError("Taulukon rivin sarakemäärä ei vastaa otsikoita.")
                lines.append("| " + " | ".join(row) + " |")
            lines.append("")
        elif kind == "callout":
            variant = block.get("variant")
            if variant not in {"note", "warning", "tip"}:
                raise ValueError(f"Tukematon callout-tyyppi: {variant!r}")
            title = block.get("title")
            header = f"!!! {variant}"
            if title:
                if '"' in title:
                    raise ValueError("Calloutin otsikko ei saa sisältää lainausmerkkiä.")
                header += f' "{norm_text(title)}"'
            lines.extend([header, ""])
            for paragraph in str(block.get("text", "")).split("\n\n"):
                if paragraph.strip():
                    lines.append("    " + norm_text(paragraph))
            lines.append("")
        else:
            raise ValueError(f"Tukematon lohkotyyppi: {kind!r}")
    return "\n".join(lines).rstrip() + "\n"


def semantic_manifest(data: dict) -> dict:
    """Palauta manifestin semanttinen sisältö ilman johdettuja kenttiä."""
    return {
        "course_id": data.get("course_id"),
        "available_languages": data.get("available_languages"),
        "default_language": data.get("default_language"),
        "titles": {key: norm_text(value) for key, value in (data.get("titles") or {}).items()},
        "descriptions": {
            key: norm_text(value) for key, value in (data.get("descriptions") or {}).items()
        },
        "modules": [
            {
                "module_id": module.get("module_id"),
                "order": module.get("order"),
                "titles": {
                    key: norm_text(value)
                    for key, value in (module.get("titles") or {}).items()
                },
                "lessons": [
                    {
                        "lesson_id": lesson.get("lesson_id"),
                        "order": lesson.get("order"),
                        "titles": {
                            key: norm_text(value)
                            for key, value in (lesson.get("titles") or {}).items()
                        },
                        "estimated_minutes": lesson.get("estimated_minutes"),
                    }
                    for lesson in module.get("lessons", [])
                ],
            }
            for module in data.get("modules", [])
        ],
    }


def project_manifest(manifest: dict, language: str) -> dict:
    """Rajoita manifesti yhteen kieleen semanttista vertailua varten."""
    return {
        "course_id": manifest["course_id"],
        "available_languages": [language],
        "default_language": language,
        "titles": {language: manifest["titles"][language]},
        "descriptions": {language: manifest["descriptions"][language]},
        "modules": [
            {
                "module_id": module["module_id"],
                "order": module["order"],
                "titles": {language: module["titles"][language]},
                "lessons": [
                    {
                        "lesson_id": lesson["lesson_id"],
                        "order": lesson["order"],
                        "titles": {language: lesson["titles"][language]},
                        "estimated_minutes": lesson["estimated_minutes"],
                    }
                    for lesson in module["lessons"]
                ],
            }
            for module in manifest["modules"]
        ],
    }


def semantic_block(block: dict) -> dict:
    """Palauta lohkon semanttinen sisältö ilman generoitua id-tunnusta."""
    kind = block.get("type")
    if kind == "heading":
        return {
            "type": kind,
            "text": norm_text(block.get("text")),
            "level": block.get("level"),
        }
    if kind == "paragraph":
        return {"type": kind, "text": norm_text(block.get("text"))}
    if kind == "table":
        return {
            "type": kind,
            "headers": [norm_text(cell) for cell in block.get("headers", [])],
            "rows": [
                [norm_text(cell) for cell in row] for row in block.get("rows", [])
            ],
        }
    if kind == "callout":
        return {
            "type": kind,
            "text": norm_text(block.get("text")),
            "variant": block.get("variant"),
            "title": norm_text(block.get("title")) or None,
        }
    raise ValueError(f"Tukematon lohkotyyppi: {kind!r}")


def semantic_lesson(data: dict) -> dict:
    """Palauta oppitunnin semanttinen sisältö."""
    return {
        "lesson_id": data.get("lesson_id"),
        "language": data.get("language"),
        "title": norm_text(data.get("title")),
        "estimated_minutes": data.get("estimated_minutes"),
        "blocks": [semantic_block(block) for block in data.get("blocks", [])],
    }


class RoundTripTest(unittest.TestCase):
    """Varmistaa, että app-JSON kulkee hubin läpi häviöttä kieli kerrallaan."""

    def env(self) -> dict[str, str]:
        """Palauta aliprosessin ympäristö."""
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        return env

    def write_json(self, path: Path, data: dict) -> None:
        """Kirjoita JSON deterministisesti."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    def build_metadata(self, manifest: dict, language: str) -> dict:
        """Muodosta yhden kielen tuotanto.json app-manifestista."""
        return {
            "course_id": manifest["course_id"],
            "title": manifest["titles"][language],
            "status": "hyväksytty",
            "language": language,
            "languages": [language],
            "default_language": language,
            "level": "B1-C2",
            "version": "1.0.0",
            "schema_version": "0.1.0",
            "owner": "Round-trip",
            "created": TODAY,
            "updated": TODAY,
            "approved_by": "RT",
            "approved_commit": "roundtrip",
            "source_registry": "lahteet/lahderekisteri.json",
            "titles": {language: manifest["titles"][language]},
            "descriptions": {language: manifest["descriptions"][language]},
            "modules": [
                {
                    "module_id": module["module_id"],
                    "order": module["order"],
                    "titles": {language: module["titles"][language]},
                }
                for module in manifest["modules"]
            ],
            "app": {
                "repo": "MipoRepo/learning-platform-app",
                "content_path": f"content-modules/{COURSE}",
            },
        }

    def write_registry(self, prod: Path) -> None:
        """Kirjoita yhden lähteen rekisteri."""
        self.write_json(
            prod / "lahteet" / "lahderekisteri.json",
            {
                "registry_version": "1.0",
                "course_id": COURSE,
                "updated": TODAY,
                "sources": [
                    {
                        "source_id": SOURCE_ID,
                        "type": "file",
                        "format": "txt",
                        "title": "Round-trip-lähde",
                        "license": "CC BY 4.0",
                        "public_citation": False,
                    }
                ],
            },
        )

    def roundtrip_language(self, manifest: dict, language: str) -> None:
        """Aja round-trip yhdelle kielelle ja vertaa semanttisesti."""
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            prod = root / "tuotanto" / "kurssit" / COURSE
            docs = root / "docs" / "kurssit" / COURSE
            (prod / "lahteet").mkdir(parents=True)
            (docs / "luonnos").mkdir(parents=True)
            (root / "skeemat").mkdir(parents=True)
            (root / "skeemat" / "VERSION").write_text("0.1.0\n", encoding="utf-8")

            self.write_json(prod / "tuotanto.json", self.build_metadata(manifest, language))
            self.write_registry(prod)

            originals: dict[str, dict] = {}
            for module in manifest["modules"]:
                for lesson in module["lessons"]:
                    relative = lesson["files"][language]
                    detail = read_json(APP_COURSE_DIR / relative)
                    slug = Path(lesson["files"][manifest["default_language"]]).stem
                    front = {
                        "id": slug,
                        "title": lesson["titles"][language],
                        "module": module["module_id"],
                        "language": language,
                        "status": "hyväksytty",
                        "sources": [SOURCE_ID],
                        "estimated_minutes": lesson["estimated_minutes"],
                    }
                    (docs / "luonnos" / f"{slug}.md").write_text(
                        render_front(front) + "\n" + blocks_to_markdown(detail["blocks"]),
                        encoding="utf-8",
                        newline="\n",
                    )
                    originals[lesson["lesson_id"]] = detail

            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--root", str(root), "--course", COURSE],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=self.env(),
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            rebuilt_manifest = read_json(prod / "sisalto" / "course.json")
            self.assertEqual(
                semantic_manifest(rebuilt_manifest),
                semantic_manifest(project_manifest(manifest, language)),
                f"Kielen {language} manifesti eroaa semanttisesti alkuperäisestä.",
            )

            rebuilt_lessons: dict[str, dict] = {}
            for module in rebuilt_manifest["modules"]:
                for lesson in module["lessons"]:
                    relative = lesson["files"][language]
                    path = prod / "sisalto" / relative
                    self.assertTrue(path.is_file(), relative)
                    rebuilt_lessons[lesson["lesson_id"]] = read_json(path)

            self.assertEqual(sorted(rebuilt_lessons), sorted(originals))
            for lesson_id, detail in originals.items():
                self.assertEqual(
                    semantic_lesson(rebuilt_lessons[lesson_id]),
                    semantic_lesson(detail),
                    f"Kielen {language} oppitunti {lesson_id} eroaa semanttisesti.",
                )

    @unittest.skipUnless(APP_AVAILABLE, "app-repoa ei ole saatavilla")
    def test_app_course_roundtrips_semantically_per_language(self) -> None:
        manifest = read_json(APP_COURSE_DIR / "course.json")
        for language in manifest["available_languages"]:
            with self.subTest(language=language):
                self.roundtrip_language(manifest, language)


if __name__ == "__main__":
    unittest.main()
