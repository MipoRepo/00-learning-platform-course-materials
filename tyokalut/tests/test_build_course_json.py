"""Testit build_course_json.py-työkalulle.

Testit rakentavat väliaikaisen hub-repon, jossa on hyväksytty kurssi,
lähderekisteri ja fi/en-luonnokset. Työkalu ajetaan aliprosessina, jotta
komentorivi, tiedostopolut ja deterministinen tuloste tulevat testatuiksi.
Testit eivät käytä verkkoa.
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
COURSE = "test-course"
MODULE = "01-perusrakenteet"
MODULE_2 = "02-aikamuodot"
LESSON = "01-01-sanajarjestys"
LESSON_2 = "02-01-aikamuodot"


def default_body(language: str = "fi") -> str:
    """Palauta rakenteellisesti kelvollinen oppitunnin runko."""
    if language == "fi":
        return """## Tavoite

Oppija osaa sanajärjestyksen. (SRC-0001#p1)

## Esimerkit

| Lause | Rakenne |
| :--- | :--- |
| She reads. | S + V + O |

!!! note "Muista"

    Sanajärjestys on tärkeä.
"""
    return """## Objective

The learner knows word order. (SRC-0001#p1)

## Examples

| Sentence | Structure |
| :--- | :--- |
| She reads. | S + V + O |

!!! note "Remember"

    Word order matters.
"""


class BuildCourseJsonTest(unittest.TestCase):
    """Varmistaa hyväksynnän, muunnoksen, determinismin ja virhetilat."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.prod = self.root / "tuotanto" / "kurssit" / COURSE
        self.docs = self.root / "docs" / "kurssit" / COURSE
        (self.prod / "lahteet").mkdir(parents=True)
        (self.docs / "luonnos" / "en").mkdir(parents=True)
        (self.root / "skeemat").mkdir(parents=True)
        self.write_file(self.root / "skeemat" / "VERSION", "0.1.0\n")
        self.write_metadata()
        self.write_registry()
        self.write_draft("fi")
        self.write_draft("en")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    # --- FIXTURET ---

    def write_file(self, path: Path, content: str) -> Path:
        """Kirjoita tiedosto ja luo puuttuvat kansiot."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        return path

    def write_metadata(self, **overrides: object) -> Path:
        """Kirjoita kurssin tuotanto.json."""
        metadata: dict[str, object] = {
            "course_id": COURSE,
            "title": "Testikurssi",
            "status": "hyväksytty",
            "language": "fi",
            "languages": ["fi", "en"],
            "default_language": "fi",
            "level": "B1",
            "version": "0.1.0",
            "schema_version": "0.1.0",
            "owner": "Testi Henkilö",
            "created": "2026-12-01",
            "updated": "2026-12-06",
            "approved_by": "MP",
            "approved_commit": "abc1234",
            "source_registry": "lahteet/lahderekisteri.json",
            "titles": {"fi": "Testikurssi", "en": "Test Course"},
            "descriptions": {"fi": "Kurssin kuvaus.", "en": "Course description."},
            "modules": [
                {
                    "module_id": MODULE,
                    "order": 1,
                    "titles": {"fi": "Perusrakenteet", "en": "Basic Structures"},
                },
            ],
        }
        metadata.update(overrides)
        return self.write_file(
            self.prod / "tuotanto.json",
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        )

    def add_second_module(self) -> None:
        """Lisää toinen moduuli tuotanto.jsonin modules-listaan."""
        metadata = json.loads((self.prod / "tuotanto.json").read_text(encoding="utf-8"))
        if any(item["module_id"] == MODULE_2 for item in metadata["modules"]):
            return
        metadata["modules"].append(
            {
                "module_id": MODULE_2,
                "order": 2,
                "titles": {"fi": "Aikamuodot", "en": "Tenses"},
            }
        )
        self.write_file(
            self.prod / "tuotanto.json",
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        )

    def write_registry(self, source_ids: list[str] | None = None) -> Path:
        """Kirjoita lähderekisteri."""
        ids = source_ids if source_ids is not None else ["SRC-0001"]
        registry = {
            "registry_version": "1.0",
            "course_id": COURSE,
            "updated": "2026-12-06",
            "sources": [
                {
                    "source_id": source_id,
                    "type": "file",
                    "format": "txt",
                    "title": f"Lähde {source_id}",
                    "license": "CC BY 4.0",
                    "public_citation": False,
                }
                for source_id in ids
            ],
        }
        return self.write_file(
            self.prod / "lahteet" / "lahderekisteri.json",
            json.dumps(registry, ensure_ascii=False, indent=2) + "\n",
        )

    def render_front(self, data: dict) -> str:
        """Muodosta YAML-front matter sanakirjasta."""
        lines = ["---"]
        for key, value in data.items():
            if isinstance(value, list):
                lines.append(f"{key}: [{', '.join(str(item) for item in value)}]")
            elif value is None:
                lines.append(f"{key}: null")
            else:
                lines.append(f"{key}: {value}")
        lines.append("---")
        return "\n".join(lines) + "\n"

    def default_front(
        self,
        lesson_slug: str = LESSON,
        language: str = "fi",
        module: str = MODULE,
    ) -> dict:
        """Palauta kelvollinen front matter."""
        title = "Sanajärjestys" if language == "fi" else "Word Order"
        return {
            "id": lesson_slug,
            "title": title,
            "module": module,
            "language": language,
            "status": "hyväksytty",
            "sources": ["SRC-0001#p1"],
            "estimated_minutes": 45,
        }

    def write_draft(
        self,
        language: str,
        lesson_slug: str = LESSON,
        *,
        module: str = MODULE,
        front: dict | None = None,
        body: str | None = None,
        filename: str | None = None,
    ) -> Path:
        """Kirjoita yksi Markdown-luonnos."""
        data = front if front is not None else self.default_front(lesson_slug, language, module)
        text = self.render_front(data) + "\n" + (body if body is not None else default_body(language))
        folder = self.docs / "luonnos" if language == "fi" else self.docs / "luonnos" / language
        return self.write_file(folder / f"{filename or lesson_slug + '.md'}", text)

    def write_second_lesson(self, language: str, *, minutes: int = 30) -> Path:
        """Kirjoita toisen moduulin oppitunti."""
        front = self.default_front(LESSON_2, language, MODULE_2)
        front["estimated_minutes"] = minutes
        front["title"] = "Aikamuodot" if language == "fi" else "Tenses"
        body = default_body(language).replace("sanajärjestyksen", "aikamuodot").replace(
            "word order", "tenses"
        )
        return self.write_draft(language, LESSON_2, module=MODULE_2, front=front, body=body)

    def run_tool(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Aja työkalu väliaikaisessa juuressa."""
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        command = [
            sys.executable,
            str(SCRIPT),
            "--root",
            str(self.root),
            "--course",
            COURSE,
            *args,
        ]
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            check=False,
        )

    def content_path(self, relative: str) -> Path:
        """Palauta generoidun tiedoston polku."""
        return self.prod / relative

    def read_json(self, relative: str) -> dict:
        """Lue generoitu JSON."""
        return json.loads(self.content_path(relative).read_text(encoding="utf-8"))

    # --- ONNISTUNUT RAKENTAMINEN ---

    def test_valid_approved_course_builds_manifest_and_lessons(self) -> None:
        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Kirjoitettu", result.stdout)

        manifest = self.read_json("sisalto/course.json")
        self.assertEqual(manifest["course_id"], COURSE)
        self.assertEqual(manifest["available_languages"], ["fi", "en"])
        self.assertEqual(manifest["default_language"], "fi")
        self.assertEqual(manifest["titles"]["fi"], "Testikurssi")
        self.assertEqual(manifest["descriptions"]["en"], "Course description.")
        self.assertEqual(manifest["estimated_hours"], 1)
        self.assertEqual(len(manifest["modules"]), 1)

        first_module = manifest["modules"][0]
        self.assertEqual(first_module["module_id"], MODULE)
        self.assertEqual(first_module["order"], 1)
        self.assertEqual(first_module["titles"]["en"], "Basic Structures")
        self.assertEqual(len(first_module["lessons"]), 1)

        lesson = first_module["lessons"][0]
        self.assertEqual(lesson["lesson_id"], "01-01")
        self.assertEqual(lesson["order"], 1)
        self.assertEqual(lesson["estimated_minutes"], 45)
        self.assertEqual(lesson["files"]["fi"], f"fi/{MODULE}/{LESSON}.json")
        self.assertEqual(lesson["files"]["en"], f"en/{MODULE}/{LESSON}.json")

    def test_lesson_blocks_are_converted_to_schema_shape(self) -> None:
        self.run_tool()

        lesson = self.read_json(f"sisalto/fi/{MODULE}/{LESSON}.json")
        self.assertEqual(lesson["lesson_id"], "01-01")
        self.assertEqual(lesson["language"], "fi")
        self.assertEqual(lesson["title"], "Sanajärjestys")
        self.assertEqual(lesson["estimated_minutes"], 45)

        self.assertEqual(
            lesson["blocks"],
            [
                {
                    "id": "b1",
                    "type": "heading",
                    "text": "Tavoite",
                    "level": 2,
                },
                {
                    "id": "b2",
                    "type": "paragraph",
                    "text": "Oppija osaa sanajärjestyksen. (SRC-0001#p1)",
                },
                {
                    "id": "b3",
                    "type": "heading",
                    "text": "Esimerkit",
                    "level": 2,
                },
                {
                    "id": "b4",
                    "type": "table",
                    "headers": ["Lause", "Rakenne"],
                    "rows": [["She reads.", "S + V + O"]],
                },
                {
                    "id": "b5",
                    "type": "callout",
                    "text": "Sanajärjestys on tärkeä.",
                    "variant": "note",
                    "title": "Muista",
                },
            ],
        )

    def test_build_report_contains_derived_fields(self) -> None:
        self.add_second_module()
        self.write_second_lesson("fi", minutes=30)
        self.write_second_lesson("en", minutes=30)

        self.run_tool()

        report = self.read_json("validointi/build.json")
        self.assertEqual(report["course_id"], COURSE)
        self.assertEqual(report["schema_version"], "0.1.0")
        self.assertEqual(report["updated"], "2026-12-06")
        self.assertEqual(report["module_count"], 2)
        self.assertEqual(report["lesson_count"], 2)
        self.assertEqual(report["estimated_minutes"], 75)
        self.assertEqual(report["estimated_hours"], 2)
        self.assertEqual(report["languages"], ["fi", "en"])
        self.assertIn("sisalto/course.json", report["files"])
        self.assertEqual(report["files"], sorted(report["files"]))

    def test_default_estimated_minutes_is_30(self) -> None:
        front = self.default_front()
        del front["estimated_minutes"]
        self.write_draft("fi", front=front)
        en_front = self.default_front(language="en")
        del en_front["estimated_minutes"]
        self.write_draft("en", front=en_front)

        self.run_tool()

        lesson = self.read_json(f"sisalto/fi/{MODULE}/{LESSON}.json")
        self.assertEqual(lesson["estimated_minutes"], 30)

    def test_output_is_deterministic(self) -> None:
        first = self.run_tool()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        before = {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted((self.prod / "sisalto").rglob("*.json"))
        }
        before["validointi/build.json"] = (self.prod / "validointi/build.json").read_bytes()

        second = self.run_tool()

        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("Ei muutoksia", second.stdout)
        after = {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted((self.prod / "sisalto").rglob("*.json"))
        }
        after["validointi/build.json"] = (self.prod / "validointi/build.json").read_bytes()
        self.assertEqual(before, after)

    # --- HYVÄKSYNTÄ ---

    def test_unapproved_course_is_rejected(self) -> None:
        self.write_metadata(status="luonnos", approved_by=None, approved_commit=None)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("hyväksytty", result.stdout)
        self.assertFalse(self.content_path("sisalto/course.json").exists())

    def test_unapproved_draft_is_rejected(self) -> None:
        front = self.default_front()
        front["status"] = "tarkistettu"
        self.write_draft("fi", front=front)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("Vain 'hyväksytty'", result.stdout)
        self.assertFalse(self.content_path("sisalto/course.json").exists())

    def test_missing_approval_metadata_is_rejected(self) -> None:
        self.write_metadata(approved_by=None)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("approved_by", result.stdout)

    # --- KIELIVERSION JA RAKENTEEN TARKISTUS ---

    def test_missing_translation_is_rejected(self) -> None:
        (self.docs / "luonnos" / "en" / f"{LESSON}.md").unlink()

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("puuttuu kielet", result.stdout)
        self.assertFalse(self.content_path("sisalto/course.json").exists())

    def test_structure_mismatch_is_rejected(self) -> None:
        body = "## Objective\n\nText. (SRC-0001#p1)\n"
        self.write_draft("en", body=body)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("lohko", result.stdout)
        self.assertFalse(self.content_path("sisalto/course.json").exists())

    def test_estimated_minutes_mismatch_is_rejected(self) -> None:
        front = self.default_front(language="en")
        front["estimated_minutes"] = 60
        self.write_draft("en", front=front)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("estimated_minutes", result.stdout)

    # --- METADATA ---

    def test_missing_modules_metadata_is_rejected(self) -> None:
        metadata = json.loads((self.prod / "tuotanto.json").read_text(encoding="utf-8"))
        del metadata["modules"]
        self.write_file(
            self.prod / "tuotanto.json",
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("'modules'", result.stdout)

    def test_missing_language_title_is_rejected(self) -> None:
        metadata = json.loads((self.prod / "tuotanto.json").read_text(encoding="utf-8"))
        del metadata["titles"]["en"]
        self.write_file(
            self.prod / "tuotanto.json",
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("titles", result.stdout)
        self.assertIn("'en'", result.stdout)

    def test_schema_version_mismatch_is_rejected(self) -> None:
        self.write_metadata(schema_version="9.9.9")

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("schema_version", result.stdout)

    def test_updated_date_must_be_iso(self) -> None:
        self.write_metadata(updated="6.12.2026")

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("YYYY-MM-DD", result.stdout)

    # --- SISÄLTÖSÄÄNNÖT ---

    def test_unknown_module_is_rejected(self) -> None:
        front = self.default_front()
        front["module"] = "09-tuntematon"
        self.write_draft("fi", front=front)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("09-tuntematon", result.stdout)

    def test_lesson_and_module_prefix_mismatch_is_rejected(self) -> None:
        self.add_second_module()
        front = self.default_front()
        front["module"] = MODULE_2
        self.write_draft("fi", front=front)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("ei kuulu moduuliin", result.stdout)

    def test_list_block_is_rejected(self) -> None:
        body = default_body() + "\n- Lista ei ole sallittu.\n"
        self.write_draft("fi", body=body)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("Lista", result.stdout)

    def test_inline_html_is_rejected(self) -> None:
        body = default_body() + "\nTeksti, jossa on <b>lihavointia</b>.\n"
        self.write_draft("fi", body=body)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("Raaka HTML", result.stdout)

    def test_invalid_callout_type_is_rejected(self) -> None:
        body = '## Tavoite\n\nTeksti. (SRC-0001#p1)\n\n!!! danger "Vaara"\n\n    Teksti.\n'
        self.write_draft("fi", body=body)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("Callout-tyyppi", result.stdout)

    def test_tip_callout_is_preserved(self) -> None:
        fi_body = '## Tavoite\n\nTeksti. (SRC-0001#p1)\n\n!!! tip "Vinkki"\n\n    Teksti.\n'
        en_body = '## Objective\n\nText. (SRC-0001#p1)\n\n!!! tip "Tip"\n\n    Text.\n'
        self.write_draft("fi", body=fi_body)
        self.write_draft("en", body=en_body)

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        lesson = self.read_json(f"sisalto/fi/{MODULE}/{LESSON}.json")
        callouts = [block for block in lesson["blocks"] if block["type"] == "callout"]
        self.assertEqual(len(callouts), 1)
        self.assertEqual(callouts[0]["variant"], "tip")
        self.assertEqual(callouts[0]["title"], "Vinkki")

    def test_unknown_source_is_rejected(self) -> None:
        front = self.default_front()
        front["sources"] = ["SRC-9999#p1"]
        self.write_draft("fi", front=front)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("SRC-9999", result.stdout)

    def test_duplicate_lesson_order_is_rejected(self) -> None:
        # Toinen oppitunti samassa moduulissa samalla 01-järjestysnumerolla.
        duplicate = "01-01-toinen-oppitunti"
        front = self.default_front(duplicate)
        self.write_draft("fi", duplicate, front=front)
        en_front = self.default_front(duplicate, "en")
        self.write_draft("en", duplicate, front=en_front)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("järjestysnumero", result.stdout)

    def test_module_without_lessons_is_rejected(self) -> None:
        self.write_metadata(
            modules=[
                {
                    "module_id": MODULE,
                    "order": 1,
                    "titles": {"fi": "Perusrakenteet", "en": "Basic Structures"},
                },
                {
                    "module_id": MODULE_2,
                    "order": 2,
                    "titles": {"fi": "Aikamuodot", "en": "Tenses"},
                },
            ]
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("ei ole yhtään hyväksyttyä oppituntia", result.stdout)

    # --- CHECK JA DRY RUN ---

    def test_check_fails_before_generation(self) -> None:
        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("vanhentunut", result.stderr)
        self.assertFalse(self.content_path("sisalto/course.json").exists())

    def test_check_passes_after_generation(self) -> None:
        generated = self.run_tool()
        self.assertEqual(generated.returncode, 0, generated.stdout + generated.stderr)

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ajan tasalla", result.stdout)

    def test_check_fails_when_generated_file_is_stale(self) -> None:
        self.run_tool()
        path = self.content_path("sisalto/course.json")
        path.write_text("{}\n", encoding="utf-8")

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("vanhentunut", result.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), "{}\n")

    def test_check_detects_stale_generated_lesson(self) -> None:
        self.run_tool()
        stale = self.content_path(f"sisalto/fi/{MODULE}/09-99-vanha.json")
        stale.write_text("{}\n", encoding="utf-8")

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("poistettava", result.stderr)

    def test_build_prunes_stale_generated_lesson(self) -> None:
        self.run_tool()
        stale = self.content_path(f"sisalto/fi/{MODULE}/09-99-vanha.json")
        stale.write_text("{}\n", encoding="utf-8")

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Poistettu", result.stdout)
        self.assertFalse(stale.exists())

    def test_dry_run_does_not_write(self) -> None:
        result = self.run_tool("--dry-run")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("DRY RUN", result.stdout)
        self.assertFalse(self.content_path("sisalto/course.json").exists())

    def test_dry_run_reports_no_changes_when_current(self) -> None:
        self.run_tool()

        result = self.run_tool("--dry-run")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ei muutoksia", result.stdout.lower())


if __name__ == "__main__":
    unittest.main()
