"""Testit validate_course.py-työkalulle.

Testit rakentavat väliaikaisen hub-rakenteen ja ajavat työkalun
aliprosessina. Ne eivät käytä verkkoa. JSON Schema -testi ohitetaan, jos
``jsonschema`` puuttuu ympäristöstä.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import jsonschema  # noqa: F401
except ImportError:  # pragma: no cover - riippuu ympäristöstä
    jsonschema = None  # type: ignore[assignment]

SCRIPT = Path(__file__).resolve().parents[1] / "validate_course.py"
COURSE = "test-course"
MODULE = "01-perusrakenteet"
LESSON = "01-01-ensimmainen"


def default_body() -> str:
    """Palauta rakenteellisesti kelvollinen oppitunnin runko."""
    return """## Tavoite

Oppija osaa asian. (SRC-0001#p1)

## Selitys

Selitys tekstinä.

## Esimerkit

| Lause | Rakenne |
| :--- | :--- |
| She reads. | S + V + O |

## Harjoitus

Kirjoita yksi lause.

## Yhteenveto

Yhteenveto.
"""


def default_blocks() -> list[dict]:
    """Palauta kelvolliset JSON-sisältölohkot."""
    return [
        {"id": "b1", "type": "heading", "text": "Otsikko", "level": 2},
        {"id": "b2", "type": "paragraph", "text": "Kappale."},
    ]


class ValidateCourseTest(unittest.TestCase):
    """Varmistaa luonnosten, JSONin ja komentorivin käyttäytymisen."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.prod = self.root / "tuotanto" / "kurssit" / COURSE
        self.docs = self.root / "docs" / "kurssit" / COURSE
        (self.prod / "lahteet").mkdir(parents=True)
        (self.docs / "luonnos").mkdir(parents=True)
        self.write_metadata()
        self.write_registry()
        self.write_plan()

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
            "status": "luonnos",
            "language": "fi",
            "languages": ["fi"],
            "default_language": "fi",
            "level": "B1",
            "version": "0.1.0",
            "updated": "2026-12-06",
            "approved_by": None,
            "approved_commit": None,
            "source_registry": "lahteet/lahderekisteri.json",
        }
        metadata.update(overrides)
        return self.write_file(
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

    def write_plan(self, modules: list[str] | None = None) -> Path:
        """Kirjoita kurssin suunnitelma moduulitaulukolla."""
        module_ids = modules if modules is not None else [MODULE]
        rows = "\n".join(
            f"| `{module_id}` | 1 | Moduulin tavoite |" for module_id in module_ids
        )
        content = (
            "# Kurssin suunnitelma\n\n"
            "## Moduulit ja oppitunnit\n\n"
            "| Moduuli | Oppitunnit | Tavoite |\n"
            "| :--- | ---: | :--- |\n"
            f"{rows}\n"
        )
        return self.write_file(self.docs / "suunnitelma.md", content)

    def write_approval_page(
        self,
        *,
        approved_by: str = "MP",
        commit: str = "abc1234",
        status: str = "hyväksytty",
    ) -> Path:
        """Kirjoita ihmisluettava hyväksyntäsivu."""
        content = (
            "# Hyväksynnän tila\n\n"
            "| Kenttä | Arvo |\n"
            "| :--- | :--- |\n"
            f"| Kurssin tila | `{status}` |\n"
            f"| Hyväksyjä | {approved_by} |\n"
            f"| Hyväksytty commit | {commit} |\n"
        )
        return self.write_file(self.docs / "hyvaksynta.md", content)

    def run_git(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Aja git-komento väliaikaisessa repossa."""
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )

    def init_git(self, name: str = "Testi Tekijä", email: str = "testi@example.invalid") -> None:
        """Alusta väliaikainen git-repo ja aseta identiteetti."""
        self.run_git("init", "-q")
        self.run_git("config", "user.name", name)
        self.run_git("config", "user.email", email)

    def commit_all(self, message: str) -> str:
        """Committoi kaikki muutokset ja palauta HEAD-tiiviste."""
        self.run_git("add", "-A")
        result = self.run_git("commit", "-q", "-m", message)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return self.run_git("rev-parse", "HEAD").stdout.strip()

    def default_front(self, lesson_id: str = LESSON, language: str = "fi") -> dict:
        """Palauta kelvollinen front matter."""
        return {
            "id": lesson_id,
            "title": "Ensimmäinen oppitunti",
            "module": MODULE,
            "language": language,
            "status": "luonnos",
            "sources": ["SRC-0001#p1"],
        }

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

    def write_draft(
        self,
        lesson_id: str = LESSON,
        *,
        language: str = "fi",
        folder: str | None = None,
        front: dict | None = None,
        body: str | None = None,
        filename: str | None = None,
    ) -> Path:
        """Kirjoita yksi Markdown-luonnos."""
        data = front if front is not None else self.default_front(lesson_id, language)
        text = self.render_front(data) + "\n" + (body if body is not None else default_body())
        target_folder = folder
        if target_folder is None:
            target_folder = "" if language == "fi" else language
        path = self.docs / "luonnos" / target_folder / f"{filename or lesson_id + '.md'}"
        return self.write_file(path, text)

    def write_json_course(
        self,
        languages: list[str] | None = None,
        *,
        blocks_by_language: dict[str, list[dict]] | None = None,
        write_lessons: bool = True,
        files_override: dict[str, str] | None = None,
        manifest_overrides: dict | None = None,
    ) -> Path:
        """Kirjoita sisalto/course.json ja kielikohtaiset oppitunnit."""
        langs = languages if languages is not None else ["fi"]
        titles = {language: f"Kurssi {language}" for language in langs}
        files = files_override or {
            language: f"{language}/{MODULE}/{LESSON}.json" for language in langs
        }
        manifest = {
            "course_id": COURSE,
            "available_languages": langs,
            "default_language": langs[0],
            "titles": titles,
            "descriptions": {language: f"Kuvaus {language}" for language in langs},
            "estimated_hours": 1,
            "modules": [
                {
                    "module_id": MODULE,
                    "order": 1,
                    "titles": titles,
                    "lessons": [
                        {
                            "lesson_id": "01-01",
                            "order": 1,
                            "titles": titles,
                            "files": files,
                            "estimated_minutes": 30,
                        }
                    ],
                }
            ],
        }
        if manifest_overrides:
            manifest.update(manifest_overrides)
        manifest_path = self.write_file(
            self.prod / "sisalto" / "course.json",
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        )

        if write_lessons:
            for language in langs:
                blocks = (blocks_by_language or {}).get(language, default_blocks())
                detail = {
                    "lesson_id": "01-01",
                    "language": language,
                    "title": f"Oppitunti {language}",
                    "estimated_minutes": 30,
                    "blocks": blocks,
                }
                self.write_file(
                    self.prod / "sisalto" / files[language],
                    json.dumps(detail, ensure_ascii=False, indent=2) + "\n",
                )
        return manifest_path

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

    # --- LUONNOKSET ---

    def test_valid_draft_passes(self) -> None:
        self.write_draft()

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Validointi onnistui", result.stdout)
        self.assertNotIn("VIRHE", result.stdout)

    def test_valid_drafts_with_language_parity_pass(self) -> None:
        self.write_metadata(languages=["fi", "en"])
        self.write_draft(language="fi")
        self.write_draft(language="en", folder="en")

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Validointi onnistui", result.stdout)

    def test_missing_front_matter_fails(self) -> None:
        self.write_file(
            self.docs / "luonnos" / f"{LESSON}.md",
            "## Tavoite\n\nTeksti ilman front matteria.\n",
        )

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("front matter", result.stdout.lower())

    def test_incomplete_front_matter_fails(self) -> None:
        front = self.default_front()
        del front["title"]
        self.write_draft(front=front)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("'title'", result.stdout)

    def test_filename_and_id_mismatch_fails(self) -> None:
        self.write_draft(filename="vaara.md")

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Tiedostonimi", result.stdout)

    def test_duplicate_lesson_id_fails(self) -> None:
        self.write_draft(filename="a.md")
        self.write_draft(filename="b.md")

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("toistuu", result.stdout)

    def test_unknown_module_fails(self) -> None:
        front = self.default_front()
        front["module"] = "09-tuntematon"
        self.write_draft(front=front)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Moduulia", result.stdout)

    def test_missing_module_in_plan_fails(self) -> None:
        self.write_plan(modules=[])
        self.write_draft()

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("moduulitunnuksia", result.stdout)

    def test_unknown_source_in_front_matter_fails(self) -> None:
        front = self.default_front()
        front["sources"] = ["SRC-9999#p1"]
        self.write_draft(front=front)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("SRC-9999", result.stdout)

    def test_unknown_inline_source_fails(self) -> None:
        body = default_body().replace("SRC-0001#p1", "SRC-9999#p1")
        self.write_draft(body=body)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("SRC-9999", result.stdout)

    def test_list_block_fails(self) -> None:
        body = default_body() + "\n- Listakohta ei ole sallittu.\n"
        self.write_draft(body=body)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Lista", result.stdout)

    def test_inline_html_fails(self) -> None:
        body = default_body() + "\nTeksti, jossa on <b>lihavointia</b>.\n"
        self.write_draft(body=body)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Raaka HTML", result.stdout)

    def test_h1_and_h4_headings_fail(self) -> None:
        body = default_body() + "\n# Iso otsikko\n\n#### Liian syvä otsikko\n"
        self.write_draft(body=body)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("H1-otsikko", result.stdout)
        self.assertIn("H4-otsikko", result.stdout)

    def test_table_column_mismatch_fails(self) -> None:
        body = default_body().replace(
            "| She reads. | S + V + O |",
            "| She reads. | S + V + O | ylimääräinen |",
        )
        self.write_draft(body=body)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("solua", result.stdout)

    def test_invalid_callout_fails(self) -> None:
        body = '## Tavoite\n\nOppija osaa. (SRC-0001#p1)\n\n!!! danger "Vaara"\n\n    Teksti.\n'
        self.write_draft(body=body)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Callout-tyyppi", result.stdout)

    def test_empty_callout_fails(self) -> None:
        body = "## Tavoite\n\nOppija osaa. (SRC-0001#p1)\n\n!!! note\n"
        self.write_draft(body=body)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Callout on tyhjä", result.stdout)

    def test_missing_translation_fails(self) -> None:
        self.write_metadata(languages=["fi", "en"])
        self.write_draft(language="fi")

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Kieliversio puuttuu", result.stdout)

    def test_translation_structure_mismatch_fails(self) -> None:
        self.write_metadata(languages=["fi", "en"])
        self.write_draft(language="fi")
        english_body = """## Objective

The learner knows the topic. (SRC-0001#p1)

## Summary

Summary.
"""
        self.write_draft(language="en", folder="en", body=english_body)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("eroaa", result.stdout)

    def test_language_path_mismatch_fails(self) -> None:
        self.write_metadata(languages=["fi", "en"])
        front = self.default_front(language="en")
        self.write_draft(language="en", folder="", front=front)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("kansiossa", result.stdout)

    def test_security_patterns_fail(self) -> None:
        body = default_body() + "\nKatso 127.0.0.1 ja C:\\salainen\\polku.\n"
        self.write_draft(body=body)

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Loopback", result.stdout)
        self.assertIn("Absoluuttinen", result.stdout)

    def test_require_approved_fails_for_draft(self) -> None:
        self.write_draft()

        result = self.run_tool("--drafts", "--require-approved")

        self.assertEqual(result.returncode, 1)
        self.assertIn("hyväksytty", result.stdout)

    def test_require_approved_passes_when_all_approved(self) -> None:
        self.write_metadata(
            status="hyväksytty",
            approved_by="MP",
            approved_commit="abc1234",
        )
        self.write_approval_page()
        front = self.default_front()
        front["status"] = "hyväksytty"
        self.write_draft(front=front)

        result = self.run_tool("--drafts", "--require-approved")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_approved_course_without_approval_page_fails(self) -> None:
        self.write_metadata(
            status="hyväksytty",
            approved_by="MP",
            approved_commit="abc1234",
        )
        self.write_draft()

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Hyväksyntäsivu puuttuu", result.stdout)

    def test_approval_page_must_match_metadata(self) -> None:
        self.write_metadata(
            status="hyväksytty",
            approved_by="MP",
            approved_commit="abc1234",
        )
        self.write_approval_page(approved_by="Toinen Henkilö", commit="abc1234")

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("ei mainita hyväksyjää", result.stdout)

    def test_malformed_approved_commit_fails(self) -> None:
        self.write_metadata(
            status="hyväksytty",
            approved_by="MP",
            approved_commit="hyväksytty",
        )
        self.write_approval_page(commit="hyväksytty")

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("hex-tiiviste", result.stdout)

    def test_automation_cannot_be_approver(self) -> None:
        self.write_metadata(
            status="hyväksytty",
            approved_by="Claude",
            approved_commit="abc1234",
        )
        self.write_approval_page(approved_by="Claude")

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("näyttää automaatiolta", result.stdout)

    def prepare_history_course(self, name: str = "Testi Tekijä") -> None:
        """Rakenna hyväksytty kurssi, jonka commit on oikeasti olemassa."""
        self.init_git(name=name)
        self.write_metadata(
            status="hyväksytty",
            approved_by="MP",
            approved_commit="0000000",
        )
        self.write_approval_page(commit="0000000")
        front = self.default_front()
        front["status"] = "hyväksytty"
        self.write_draft(front=front)
        commit = self.commit_all("Tallenna hyväksyntä")
        self.write_metadata(
            status="hyväksytty",
            approved_by="MP",
            approved_commit=commit,
        )
        self.write_approval_page(commit=commit)
        self.commit_all("Kirjaa hyväksyntäcommit")

    def test_approval_history_passes_for_human_commit(self) -> None:
        self.prepare_history_course()

        result = self.run_tool("--drafts", "--approval-history")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_approval_history_rejects_missing_commit(self) -> None:
        self.init_git()
        self.write_metadata(
            status="hyväksytty",
            approved_by="MP",
            approved_commit="deadbeef",
        )
        self.write_approval_page(commit="deadbeef")
        self.commit_all("Tallenna hyväksyntä")

        result = self.run_tool("--drafts", "--approval-history")

        self.assertEqual(result.returncode, 1)
        self.assertIn("ei löydy git-historiasta", result.stdout)

    def test_approval_history_rejects_automation_commit(self) -> None:
        self.prepare_history_course(name="Claude Bot")

        result = self.run_tool("--drafts", "--approval-history")

        self.assertEqual(result.returncode, 1)
        self.assertIn("automaation tekemältä", result.stdout)

    def test_approval_history_rejects_commit_without_approval_files(self) -> None:
        self.init_git()
        self.write_file(self.root / "README.md", "# Repo\n")
        self.run_git("add", "README.md")
        committed = self.run_git("commit", "-q", "-m", "Alusta repo")
        self.assertEqual(committed.returncode, 0, committed.stdout + committed.stderr)
        unrelated = self.run_git("rev-parse", "HEAD").stdout.strip()
        self.write_metadata(
            status="hyväksytty",
            approved_by="MP",
            approved_commit=unrelated,
        )
        self.write_approval_page(commit=unrelated)
        self.commit_all("Lisää kurssi")

        result = self.run_tool("--drafts", "--approval-history")

        self.assertEqual(result.returncode, 1)
        self.assertIn("ei muuta hyvaksynta.md", result.stdout)

    def test_strict_turns_warning_into_failure(self) -> None:
        body = (
            "## Tavoite\n\nOppija osaa. (SRC-0001#p1)\n\n"
            "## Esimerkit\n\n| Lause | Rakenne |\n| :--- | :--- |\n"
        )
        self.write_draft(body=body)

        normal = self.run_tool("--drafts")
        strict = self.run_tool("--drafts", "--strict")

        self.assertEqual(normal.returncode, 0, normal.stdout + normal.stderr)
        self.assertIn("varoituksia", normal.stdout)
        self.assertEqual(strict.returncode, 1)
        self.assertIn("--strict", strict.stdout)

    def test_empty_drafts_directory_passes_with_note(self) -> None:
        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("oppituntiluonnoksia", result.stdout)

    # --- JSON ---

    def test_valid_json_passes(self) -> None:
        self.write_json_course()

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Validointi onnistui", result.stdout)

    def test_valid_two_language_json_passes(self) -> None:
        self.write_json_course(languages=["fi", "en"])

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_json_missing_lesson_file_fails(self) -> None:
        self.write_json_course(write_lessons=False)

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("ei löytynyt", result.stdout)

    def test_json_invalid_block_type_fails(self) -> None:
        blocks = default_blocks() + [{"id": "b3", "type": "video", "text": "x"}]
        self.write_json_course(blocks_by_language={"fi": blocks})

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("ei ole sallittu", result.stdout)

    def test_json_table_row_width_mismatch_fails(self) -> None:
        blocks = default_blocks() + [
            {
                "id": "b3",
                "type": "table",
                "headers": ["A", "B"],
                "rows": [["1", "2", "3"]],
            }
        ]
        self.write_json_course(blocks_by_language={"fi": blocks})

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("odotettiin 2", result.stdout)

    def test_json_course_id_mismatch_fails(self) -> None:
        self.write_json_course(manifest_overrides={"course_id": "other-course"})

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("course_id", result.stdout)

    def test_json_language_parity_mismatch_fails(self) -> None:
        english_blocks = default_blocks() + [
            {"id": "b3", "type": "paragraph", "text": "Ylimääräinen kappale."}
        ]
        self.write_json_course(
            languages=["fi", "en"],
            blocks_by_language={"fi": default_blocks(), "en": english_blocks},
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("kieliversio", result.stdout.lower())

    def test_json_path_outside_content_dir_fails(self) -> None:
        self.write_json_course(
            files_override={"fi": "../salainen/01-01.json"},
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("turvallinen", result.stdout)

    @unittest.skipUnless(jsonschema is not None, "jsonschema ei ole asennettu")
    def test_json_schema_validation_runs_when_schema_exists(self) -> None:
        self.write_json_course()
        schema = {
            "type": "object",
            "required": ["schema_version"],
            "properties": {"schema_version": {"type": "string"}},
        }
        self.write_file(
            self.root / "skeemat" / "course.schema.json",
            json.dumps(schema, ensure_ascii=False, indent=2) + "\n",
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 1)
        self.assertIn("skeema", result.stdout.lower())
        self.assertIn("schema_version", result.stdout)

    def test_json_require_approved_fails_for_draft_course(self) -> None:
        self.write_json_course()

        result = self.run_tool("--require-approved")

        self.assertEqual(result.returncode, 1)
        self.assertIn("hyväksytty", result.stdout)

    # --- KONFIGURAATIOVIRHEET ---

    def test_missing_metadata_exits_2(self) -> None:
        (self.prod / "tuotanto.json").unlink()

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 2)
        self.assertIn("metadataa", result.stderr)

    def test_missing_registry_exits_2(self) -> None:
        (self.prod / "lahteet" / "lahderekisteri.json").unlink()

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 2)
        self.assertIn("Lähderekisteriä", result.stderr)

    def test_missing_plan_exits_2(self) -> None:
        (self.docs / "suunnitelma.md").unlink()

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 2)
        self.assertIn("suunnitelmaa", result.stderr)

    def test_missing_course_json_exits_2(self) -> None:
        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("course.json", result.stderr)

    def test_metadata_course_id_mismatch_fails(self) -> None:
        self.write_metadata(course_id="other-course")
        self.write_draft()

        result = self.run_tool("--drafts")

        self.assertEqual(result.returncode, 1)
        self.assertIn("eroavat", result.stdout)



if __name__ == "__main__":
    unittest.main()
