"""Testit promptien rakennesopimukselle.

Testit eivät kutsu tekoälyä. Ne varmistavat, että jokainen prompti on
versioitu, sisältää pakolliset osiot ja turvarajat eikä vuoda salaisuuksia
tai absoluuttisia polkuja. Toiminnallinen testi ajetaan erikseen oikealla
lähteellä ja kirjataan ``ajot/``-lokkiin.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "promptit"

PROMPT_NAMES = [
    "00-jarjestelma.md",
    "01-lahteet.md",
    "02-kurssirunko.md",
    "03-oppitunti.md",
    "04-kaannos.md",
    "05-validointi.md",
    "06-korjaus.md",
]

REQUIRED_SECTIONS = [
    "## Tehtävä",
    "## Syötteet",
    "## Tulos",
    "## Tarkistuslista",
    "## Pysäytys",
]

ABSOLUTE_PATH_RE = re.compile(r"[A-Za-z]:\\|/Users/|/home/")
SECRET_RE = re.compile(
    r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}"
)
FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def parse_front_matter(text: str) -> dict[str, object]:
    """Lue promptin YAML-front matter ilman ulkoista kirjastoa."""
    match = FRONT_MATTER_RE.match(text)
    if not match:
        raise AssertionError("Front matter puuttuu.")

    data: dict[str, object] = {}
    current: str | None = None
    for raw_line in match.group(1).splitlines():
        line = raw_line.rstrip()
        if not line.strip():
            continue
        stripped = line.strip()
        if stripped.startswith("- "):
            if current is None:
                raise AssertionError("Listan arvo ilman kenttää.")
            values = data.setdefault(current, [])
            if not isinstance(values, list):
                raise AssertionError(f"Kenttä {current!r} ei ole lista.")
            values.append(stripped[2:].strip())
            continue
        if ":" not in line:
            raise AssertionError(f"Tuntematon front matter -rivi: {line!r}")
        key, value = line.split(":", 1)
        current = key.strip()
        cleaned = value.strip().strip('"')
        data[current] = cleaned if cleaned else []
    return data


class PromptContractTest(unittest.TestCase):
    """Varmistaa promptien version, rakenteen ja turvarajat."""

    def read_prompt(self, name: str) -> str:
        path = PROMPTS_DIR / name
        self.assertTrue(path.is_file(), f"Prompti puuttuu: {name}")
        return path.read_text(encoding="utf-8")

    def test_all_seven_prompts_exist(self) -> None:
        found = sorted(path.name for path in PROMPTS_DIR.glob("0*.md"))
        self.assertEqual(found, PROMPT_NAMES)

    def test_front_matter_is_complete_and_versioned(self) -> None:
        for name in PROMPT_NAMES:
            with self.subTest(prompt=name):
                data = parse_front_matter(self.read_prompt(name))
                for key in ("prompt", "version", "updated", "language", "inputs", "outputs"):
                    self.assertIn(key, data, f"Kenttä {key} puuttuu: {name}")

                self.assertEqual(data["prompt"], name.removesuffix(".md"))
                self.assertRegex(str(data["version"]), r"^\d+\.\d+$")
                self.assertRegex(str(data["updated"]), r"^\d{4}-\d{2}-\d{2}$")
                self.assertEqual(data["language"], "fi")
                self.assertIsInstance(data["inputs"], list)
                self.assertIsInstance(data["outputs"], list)
                self.assertTrue(data["inputs"], f"Syötteet puuttuvat: {name}")
                self.assertTrue(data["outputs"], f"Tulokset puuttuvat: {name}")

    def test_required_sections_exist(self) -> None:
        for name in PROMPT_NAMES:
            with self.subTest(prompt=name):
                text = self.read_prompt(name)
                for section in REQUIRED_SECTIONS:
                    self.assertIn(section, text, f"Osio {section} puuttuu: {name}")
                if name != "00-jarjestelma.md":
                    self.assertIn("## Säännöt", text, f"Sääntöosio puuttuu: {name}")

    def test_guardrails_are_present(self) -> None:
        for name in PROMPT_NAMES:
            with self.subTest(prompt=name):
                text = self.read_prompt(name)
                lowered = text.lower()
                self.assertIn("älä hyväksy", lowered, f"Hyväksyntäkielto puuttuu: {name}")
                self.assertIn("älä keksi", lowered, f"Lähdekielto puuttuu: {name}")
                self.assertIn("lähde", lowered, f"Lähdemaininta puuttuu: {name}")

    def test_no_secrets_or_absolute_paths(self) -> None:
        for name in PROMPT_NAMES:
            with self.subTest(prompt=name):
                text = self.read_prompt(name)
                self.assertNotIn("127.0.0.1", text, f"Kielletty osoite: {name}")
                self.assertIsNone(ABSOLUTE_PATH_RE.search(text), f"Absoluuttinen polku: {name}")
                self.assertIsNone(SECRET_RE.search(text), f"Mahdollinen salaisuus: {name}")

    def test_system_prompt_defines_block_contract(self) -> None:
        text = self.read_prompt("00-jarjestelma.md")
        for block in ("heading", "paragraph", "table", "callout"):
            self.assertIn(block, text)
        for key in ("id", "title", "module", "language", "status", "sources"):
            self.assertIn(f"`{key}`", text)
        self.assertIn("prompt injection", text.lower())

    def test_source_prompt_requires_citations_and_license(self) -> None:
        text = self.read_prompt("01-lahteet.md")
        self.assertIn("SRC-0001#p12", text)
        self.assertIn("lisenssi", text.lower())
        self.assertIn("lahteet-yhteenveto.md", text)
        self.assertIn("vaatii_tarkistuksen", text)

    def test_course_structure_prompt_requires_modules_and_cefr(self) -> None:
        text = self.read_prompt("02-kurssirunko.md")
        for token in ("module_id", "lesson_id", "CEFR", "suunnitelma.md"):
            self.assertIn(token, text)

    def test_lesson_prompt_requires_sections_and_front_matter(self) -> None:
        text = self.read_prompt("03-oppitunti.md")
        for section in (
            "## Tavoite",
            "## Selitys",
            "## Esimerkit",
            "## Harjoitus",
            "## Yhteenveto",
        ):
            self.assertIn(section, text)
        self.assertIn("luonnos/<oppitunti-id>.md", text)
        for key in ("id:", "title:", "module:", "language:", "status:", "sources:"):
            self.assertIn(key, text)

    def test_translation_prompt_preserves_structure(self) -> None:
        text = self.read_prompt("04-kaannos.md")
        self.assertIn("luonnos/en/", text)
        self.assertIn("language: en", text)
        self.assertIn("järjestys", text.lower())
        self.assertIn("Älä lisää", text)

    def test_validation_prompt_is_read_only(self) -> None:
        text = self.read_prompt("05-validointi.md")
        for severity in ("`esto`", "`virhe`", "`varoitus`", "`huomio`"):
            self.assertIn(severity, text)
        self.assertIn("Älä korjaa", text)
        self.assertIn("validate_course.py", text)

    def test_repair_prompt_is_minimal_and_does_not_approve(self) -> None:
        text = self.read_prompt("06-korjaus.md")
        self.assertIn("pienin mahdollinen", text)
        self.assertIn("Älä muuta `status`-kenttää", text)
        self.assertIn("Älä kirjoita JSONia", text)

    def test_readme_lists_prompts_and_versions(self) -> None:
        readme = (PROMPTS_DIR / "README.md").read_text(encoding="utf-8")
        for name in PROMPT_NAMES:
            self.assertIn(f"`{name}`", readme)
        self.assertNotIn("tulossa", readme)
        self.assertEqual(readme.count("| 1.0 | valmis |"), len(PROMPT_NAMES))


if __name__ == "__main__":
    unittest.main()
