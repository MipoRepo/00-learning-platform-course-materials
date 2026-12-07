"""Testit sync_schema.py-työkalulle.

Testit rakentavat väliaikaisen hub- ja app-repon, joissa on pienet
Pydantic-mallit. Työkalu ajetaan aliprosessina, jotta import-polut ja
komentorivin käyttäytyminen tulevat testatuiksi oikeasti. Testit eivät
käytä verkkoa.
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
    import jsonschema
except ImportError:  # pragma: no cover - riippuu ympäristöstä
    jsonschema = None  # type: ignore[assignment]

SCRIPT = Path(__file__).resolve().parents[1] / "sync_schema.py"

APP_SCHEMAS = '''"""Testisovelluksen Pydantic-mallit."""

from typing import Dict, List, Optional

from pydantic import BaseModel


class ContentBlock(BaseModel):
    id: str
    type: str
    text: Optional[str] = None
    level: Optional[int] = None
    headers: Optional[List[str]] = None
    rows: Optional[List[List[str]]] = None
    variant: Optional[str] = None
    title: Optional[str] = None


class LessonDetail(BaseModel):
    lesson_id: str
    language: str
    title: str
    estimated_minutes: int
    blocks: List[ContentBlock]


class LessonReference(BaseModel):
    lesson_id: str
    order: int
    titles: Dict[str, str]
    files: Dict[str, str]
    estimated_minutes: int


class ModuleInfo(BaseModel):
    module_id: str
    order: int
    titles: Dict[str, str]
    lessons: List[LessonReference]


class CourseManifest(BaseModel):
    course_id: str
    available_languages: List[str]
    default_language: str
    titles: Dict[str, str]
    descriptions: Dict[str, str]
    estimated_hours: int
    modules: List[ModuleInfo]
'''


class SyncSchemaTest(unittest.TestCase):
    """Varmistaa generoinnin, determinismin ja check-tilan."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root = self.base / "hub"
        self.app_root = self.base / "app"
        (self.root / "skeemat").mkdir(parents=True)
        (self.root / "skeemat" / "VERSION").write_text("0.1.0\n", encoding="utf-8")
        self.write_app_schemas()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    # --- FIXTURET ---

    def write_file(self, path: Path, content: str) -> Path:
        """Kirjoita tiedosto ja luo puuttuvat kansiot."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        return path

    def write_app_schemas(self, content: str | None = None) -> Path:
        """Kirjoita app-repon backend/schemas.py."""
        return self.write_file(
            self.app_root / "backend" / "schemas.py",
            APP_SCHEMAS if content is None else content,
        )

    def run_tool(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Aja työkalu väliaikaisilla juurilla."""
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        command = [
            sys.executable,
            str(SCRIPT),
            "--root",
            str(self.root),
            "--app-root",
            str(self.app_root),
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

    def schema_path(self, name: str = "course.schema.json") -> Path:
        """Palauta skeematiedoston polku."""
        return self.root / "skeemat" / name

    def read_schema(self, name: str = "course.schema.json") -> dict:
        """Lue generoitu skeema sanakirjana."""
        return json.loads(self.schema_path(name).read_text(encoding="utf-8"))

    # --- GENEROINTI ---

    def test_generates_all_five_schemas(self) -> None:
        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        expected = {
            "course.schema.json": "CourseManifest",
            "module.schema.json": "ModuleInfo",
            "lesson-reference.schema.json": "LessonReference",
            "lesson-detail.schema.json": "LessonDetail",
            "content-block.schema.json": "ContentBlock",
        }
        for filename, title in expected.items():
            path = self.schema_path(filename)
            self.assertTrue(path.is_file(), filename)
            schema = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(schema["title"], title, filename)
            self.assertEqual(schema["type"], "object", filename)

    def test_course_schema_contains_nested_definitions(self) -> None:
        self.run_tool()

        schema = self.read_schema()

        self.assertIn("$defs", schema)
        self.assertIn("ModuleInfo", schema["$defs"])
        self.assertIn("LessonReference", schema["$defs"])
        self.assertIn("course_id", schema["properties"])
        self.assertIn("modules", schema["required"])

    def test_lesson_detail_schema_references_content_block(self) -> None:
        self.run_tool()

        schema = self.read_schema("lesson-detail.schema.json")

        blocks = schema["properties"]["blocks"]
        self.assertEqual(blocks["type"], "array")
        self.assertEqual(blocks["items"]["$ref"], "#/$defs/ContentBlock")
        self.assertIn("ContentBlock", schema["$defs"])

    def test_output_is_deterministic_across_runs(self) -> None:
        first = self.run_tool()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        original = {
            name: self.schema_path(name).read_bytes()
            for name in (
                "course.schema.json",
                "module.schema.json",
                "lesson-reference.schema.json",
                "lesson-detail.schema.json",
                "content-block.schema.json",
            )
        }

        second = self.run_tool()
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("Ei muutoksia", second.stdout)
        for name, data in original.items():
            self.assertEqual(self.schema_path(name).read_bytes(), data, name)

    def test_generated_schema_is_valid_json_schema(self) -> None:
        if jsonschema is None:
            self.skipTest("jsonschema ei ole asennettu")

        self.run_tool()

        for name in (
            "course.schema.json",
            "module.schema.json",
            "lesson-reference.schema.json",
            "lesson-detail.schema.json",
            "content-block.schema.json",
        ):
            schema = self.read_schema(name)
            validator_class = jsonschema.validators.validator_for(schema)
            validator_class.check_schema(schema)

    # --- CHECK-TILA ---

    def test_check_fails_when_schemas_are_missing(self) -> None:
        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("vanhentuneet", result.stderr)
        self.assertIn("course.schema.json", result.stderr)
        self.assertFalse(self.schema_path().exists())

    def test_check_passes_after_generation(self) -> None:
        generated = self.run_tool()
        self.assertEqual(generated.returncode, 0, generated.stdout + generated.stderr)

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ajan tasalla", result.stdout)

    def test_check_fails_when_schema_is_stale(self) -> None:
        self.run_tool()
        path = self.schema_path()
        path.write_text("{}\n", encoding="utf-8")

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("vanhentuneet", result.stderr)
        self.assertIn("course.schema.json", result.stderr)
        self.assertIn("sync_schema.py", result.stderr)

    def test_check_does_not_rewrite_stale_schema(self) -> None:
        self.run_tool()
        path = self.schema_path()
        path.write_text("{}\n", encoding="utf-8")

        self.run_tool("--check")

        self.assertEqual(path.read_text(encoding="utf-8"), "{}\n")

    # --- DRY RUN ---

    def test_dry_run_reports_changes_without_writing(self) -> None:
        result = self.run_tool("--dry-run")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("DRY RUN", result.stdout)
        self.assertIn("course.schema.json", result.stdout)
        self.assertFalse(self.schema_path().exists())

    def test_dry_run_reports_no_changes_when_current(self) -> None:
        self.run_tool()

        result = self.run_tool("--dry-run")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ei muutoksia", result.stdout.lower())

    # --- VIRHETILANTEET ---

    def test_missing_app_schemas_exits_2(self) -> None:
        (self.app_root / "backend" / "schemas.py").unlink()

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("App-repon skeemaa ei löytynyt", result.stderr)

    def test_missing_model_exits_2(self) -> None:
        broken = APP_SCHEMAS.replace("class CourseManifest", "class JotainMuuta")
        self.write_app_schemas(broken)

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("puuttuu malli CourseManifest", result.stderr)

    def test_broken_app_schemas_exits_2(self) -> None:
        self.write_app_schemas("this is not python\n")

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("lataus epäonnistui", result.stderr)

    def test_invalid_version_exits_2(self) -> None:
        (self.root / "skeemat" / "VERSION").write_text("v1\n", encoding="utf-8")

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("Skeemaversion", result.stderr)

    def test_missing_version_file_defaults_to_0_1_0(self) -> None:
        (self.root / "skeemat" / "VERSION").unlink()

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("versio 0.1.0", result.stdout)
        self.assertFalse((self.root / "skeemat" / "VERSION").exists())

    # --- SKEEMAN KÄYTTÖ ---

    @unittest.skipUnless(jsonschema is not None, "jsonschema ei ole asennettu")
    def test_course_schema_accepts_valid_manifest(self) -> None:
        self.run_tool()
        schema = self.read_schema()
        manifest = {
            "course_id": "test-course",
            "available_languages": ["fi"],
            "default_language": "fi",
            "titles": {"fi": "Kurssi"},
            "descriptions": {"fi": "Kuvaus"},
            "estimated_hours": 5,
            "modules": [
                {
                    "module_id": "01-perusrakenteet",
                    "order": 1,
                    "titles": {"fi": "Moduuli"},
                    "lessons": [
                        {
                            "lesson_id": "01-01",
                            "order": 1,
                            "titles": {"fi": "Oppitunti"},
                            "files": {"fi": "fi/01-perusrakenteet/01-01.json"},
                            "estimated_minutes": 30,
                        }
                    ],
                }
            ],
        }

        jsonschema.validate(instance=manifest, schema=schema)

    @unittest.skipUnless(jsonschema is not None, "jsonschema ei ole asennettu")
    def test_course_schema_rejects_missing_required_field(self) -> None:
        self.run_tool()
        schema = self.read_schema()
        manifest = {
            "course_id": "test-course",
            "available_languages": ["fi"],
            "default_language": "fi",
            "titles": {"fi": "Kurssi"},
            "descriptions": {"fi": "Kuvaus"},
            "modules": [],
        }

        with self.assertRaises(jsonschema.exceptions.ValidationError):
            jsonschema.validate(instance=manifest, schema=schema)

    @unittest.skipUnless(jsonschema is not None, "jsonschema ei ole asennettu")
    def test_content_block_schema_rejects_unknown_type_only_by_schema(self) -> None:
        self.run_tool()
        schema = self.read_schema("content-block.schema.json")

        # Pydantic-malli sallii minkä tahansa merkkijonon; sisältösäännöt
        # (sallitut lohkotyypit) tarkistaa validate_course.py.
        jsonschema.validate(
            instance={"id": "b1", "type": "video"},
            schema=schema,
        )


if __name__ == "__main__":
    unittest.main()
