"""Testit koosta_todo.py-työkalulle.

Testit rakentavat väliaikaisen hub-rakenteen, jossa on pää-TODO ja
kurssien TODOt. Työkalu ajetaan aliprosessina, eikä verkkoa käytetä.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "koosta_todo.py"


def make_task(
    task_id: str,
    title: str,
    *,
    status: str = "todo",
    depends: str = "–",
    priority: str = "P0",
    stage: str = "Suunnittelu",
    updated: str = "6.12.2026",
    done_when: str = "Valmis.",
) -> dict:
    """Muodosta yksi tehtävä fixturea varten."""
    return {
        "id": task_id,
        "title": title,
        "status": status,
        "depends": depends,
        "priority": priority,
        "stage": stage,
        "updated": updated,
        "done_when": done_when,
    }


class KoostaTodoTest(unittest.TestCase):
    """Varmistaa dashboardin luvut, seuraavan tehtävän ja check-tilan."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.courses_root = self.root / "tuotanto" / "kurssit"
        self.public_root = self.root / "docs" / "kurssit"
        self.courses_root.mkdir(parents=True)
        self.public_root.mkdir(parents=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write_main_todo(
        self,
        groups: list[tuple[str, list[dict]]],
        *,
        version: str = "1.5",
        date: str = "6.12.2026",
        state: str = "Toteutus käynnissä",
    ) -> Path:
        """Kirjoita pää-TODO Markdown-taulukoina."""
        lines = [
            "# Testi-TODO",
            "",
            f"**Versio:** {version}  ",
            f"**Päiväys:** {date}  ",
            f"**Tila:** {state}  ",
            "",
        ]
        for stage, tasks in groups:
            lines.extend(
                [
                    f"### {stage}",
                    "",
                    "| ID | Tehtävä | Prio | Riippuu | Tila | Päivitetty | Valmis kun |",
                    "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
                ]
            )
            for task in tasks:
                lines.append(
                    f"| {task['id']} | {task['title']} | {task['priority']} "
                    f"| {task['depends']} | {task['status']} | {task['updated']} "
                    f"| {task['done_when']} |"
                )
            lines.append("")

        path = self.root / "todo.md"
        path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        return path

    def write_course(
        self,
        course_id: str = "alpha",
        *,
        title: str = "Testikurssi",
        status: str = "luonnos",
        tasks: list[dict] | None = None,
        public_index: bool = True,
    ) -> Path:
        """Kirjoita kurssin metadata, TODO ja valinnainen etusivu."""
        course_dir = self.courses_root / course_id
        course_dir.mkdir(parents=True)
        metadata = {
            "course_id": course_id,
            "title": title,
            "status": status,
            "language": "fi",
            "languages": ["fi", "en"],
            "updated": "2026-12-06",
        }
        (course_dir / "tuotanto.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        public_dir = self.public_root / course_id
        public_dir.mkdir(parents=True, exist_ok=True)
        if public_index:
            (public_dir / "index.md").write_text(
                f"# {title}\n\nKurssisivu.\n",
                encoding="utf-8",
            )

        lines = [
            "---",
            f"title: {title} – TODO",
            "---",
            "",
            f"# {title} – kurssin TODO",
            "",
            "| Tila | Merkitys |",
            "| :--- | :--- |",
            "| `todo` | ei aloitettu |",
            "",
            "## Tehtävät",
            "",
            "| ID | Vaihe | Tehtävä | Riippuu | Tila | Valmis kun |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
        for task in tasks or []:
            lines.append(
                f"| {task['id']} | {task['stage']} | {task['title']} "
                f"| {task['depends']} | {task['status']} | {task['done_when']} |"
            )
        (public_dir / "todo.md").write_text(
            "\n".join(lines) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        return course_dir

    def run_tool(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Aja työkalu väliaikaisessa juuressa."""
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        command = [sys.executable, str(SCRIPT), "--root", str(self.root), *args]
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            check=False,
        )

    def dashboard_path(self) -> Path:
        """Dashboardin polku."""
        return self.root / "docs" / "kurssien-tila.md"

    def test_generates_summary_stages_courses_and_review_queue(self) -> None:
        self.write_main_todo(
            [
                (
                    "Vaihe 1 – Runko",
                    [
                        make_task("HUB-001", "Eka tehtävä", status="done"),
                        make_task("HUB-002", "Toka tehtävä", depends="HUB-001"),
                    ],
                ),
                (
                    "Vaihe 2 – Lähdeputki",
                    [
                        make_task(
                            "HUB-003",
                            "Kolmas tehtävä",
                            status="doing",
                            depends="HUB-002",
                        ),
                    ],
                ),
                (
                    "Vaihe 6 – v1.1 backlog",
                    [
                        make_task(
                            "HUB-070",
                            "Backlog-tehtävä",
                            priority="P2",
                            stage="Vaihe 6 – v1.1 backlog",
                        ),
                    ],
                ),
            ]
        )
        self.write_course(
            tasks=[
                make_task("FEC-001", "Kurssin eka", status="done"),
                make_task(
                    "FEC-002",
                    "Kurssin tarkistus",
                    status="review",
                    depends="FEC-001",
                ),
                make_task("FEC-003", "Kurssin seuraava", depends="FEC-001"),
            ]
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Päivitetty 1 sivu", result.stdout)

        dashboard = self.dashboard_path().read_text(encoding="utf-8")
        self.assertIn("# Kurssituotannon tila", dashboard)
        self.assertIn("| Tehtäviä yhteensä | 7 |", dashboard)
        self.assertIn("| Valmiit | 2 |", dashboard)
        self.assertIn("| Työn alla | 1 |", dashboard)
        self.assertIn("| Tarkistuksessa | 1 |", dashboard)
        self.assertIn("| Estetty | 0 |", dashboard)
        self.assertIn("| Aloittamatta | 3 |", dashboard)
        self.assertIn("| Valmiusaste | 29 % |", dashboard)
        self.assertIn("| MVP-valmius | 33 % (2/6) |", dashboard)

        self.assertIn(
            "| Vaihe 1 – Runko | 2 | 1 | 0 | 1 | 50 % |", dashboard
        )
        self.assertIn(
            "| Vaihe 2 – Lähdeputki | 1 | 0 | 1 | 0 | 0 % |", dashboard
        )
        self.assertIn(
            "| Vaihe 6 – v1.1 backlog | 1 | 0 | 0 | 1 | 0 % |", dashboard
        )

        self.assertIn("**HUB-003** – Kolmas tehtävä", dashboard)
        self.assertIn(
            "[Testikurssi](kurssit/alpha/index.md)", dashboard
        )
        self.assertIn("| 3 | 1 | 33 % |", dashboard)
        self.assertIn(
            "[FEC-003](kurssit/alpha/todo.md) – Kurssin seuraava", dashboard
        )

        self.assertIn("Ei kirjattuja estoja.", dashboard)
        self.assertIn("## Tarkistusjono", dashboard)
        self.assertIn("FEC-002 – Kurssin tarkistus", dashboard)

    def test_next_task_is_first_ready_todo_when_nothing_is_in_progress(self) -> None:
        self.write_main_todo(
            [
                (
                    "Vaihe 1 – Runko",
                    [
                        make_task("HUB-001", "Valmis", status="done"),
                        make_task("HUB-002", "Valmis aloittaa", depends="HUB-001"),
                        make_task("HUB-003", "Odottaa", depends="HUB-002"),
                    ],
                )
            ]
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        dashboard = self.dashboard_path().read_text(encoding="utf-8")
        self.assertIn("**HUB-002** – Valmis aloittaa", dashboard)
        self.assertNotIn("**HUB-003**", dashboard)

    def test_external_dependency_is_a_blocker_and_not_ready(self) -> None:
        self.write_main_todo(
            [
                (
                    "Vaihe 4 – JSON ja vienti",
                    [
                        make_task(
                            "HUB-050",
                            "Skeematyökalu",
                            depends="app-repo",
                        )
                    ],
                )
            ]
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        dashboard = self.dashboard_path().read_text(encoding="utf-8")
        self.assertIn('!!! warning "Ei seuraavaa tehtävää"', dashboard)
        self.assertIn("| Pää-TODO | HUB-050 | ulkoinen riippuvuus: app-repo |", dashboard)

    def test_is_idempotent(self) -> None:
        self.write_main_todo(
            [("Vaihe 1 – Runko", [make_task("HUB-001", "Eka")])]
        )
        self.write_course(tasks=[make_task("FEC-001", "Kurssin eka")])

        first = self.run_tool()
        self.assertEqual(first.returncode, 0, first.stderr)
        before = self.dashboard_path().read_bytes()

        second = self.run_tool()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("Ei muutoksia.", second.stdout)
        self.assertEqual(self.dashboard_path().read_bytes(), before)

    def test_check_passes_when_dashboard_is_current(self) -> None:
        self.write_main_todo(
            [("Vaihe 1 – Runko", [make_task("HUB-001", "Eka")])]
        )
        self.assertEqual(self.run_tool().returncode, 0)

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ajan tasalla", result.stdout)

    def test_check_detects_manual_change_without_overwriting(self) -> None:
        self.write_main_todo(
            [("Vaihe 1 – Runko", [make_task("HUB-001", "Eka")])]
        )
        self.assertEqual(self.run_tool().returncode, 0)

        self.dashboard_path().write_text(
            self.dashboard_path().read_text(encoding="utf-8") + "\nKäsin lisätty.\n",
            encoding="utf-8",
        )

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("kurssien-tila.md", result.stderr)
        self.assertIn("Käsin lisätty.", self.dashboard_path().read_text(encoding="utf-8"))

    def test_check_detects_missing_dashboard(self) -> None:
        self.write_main_todo(
            [("Vaihe 1 – Runko", [make_task("HUB-001", "Eka")])]
        )
        self.assertEqual(self.run_tool().returncode, 0)
        self.dashboard_path().unlink()

        result = self.run_tool("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("kurssien-tila.md", result.stderr)
        self.assertFalse(self.dashboard_path().exists())

    def test_invalid_task_status_fails(self) -> None:
        self.write_main_todo(
            [("Vaihe 1 – Runko", [make_task("HUB-001", "Eka", status="kesken")])]
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("Tuntematon tila", result.stderr)
        self.assertFalse(self.dashboard_path().exists())

    def test_duplicate_task_id_fails(self) -> None:
        self.write_main_todo(
            [
                (
                    "Vaihe 1 – Runko",
                    [
                        make_task("HUB-001", "Eka"),
                        make_task("HUB-001", "Toka"),
                    ],
                )
            ]
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("kahdesti", result.stderr)

    def test_missing_dependency_fails(self) -> None:
        self.write_main_todo(
            [("Vaihe 1 – Runko", [make_task("HUB-001", "Eka", depends="HUB-999")])]
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("riippuvuutta HUB-999", result.stderr)

    def test_missing_course_todo_fails(self) -> None:
        course_dir = self.write_course(tasks=[make_task("FEC-001", "Eka")])
        self.write_main_todo(
            [("Vaihe 1 – Runko", [make_task("HUB-001", "Eka")])]
        )
        (self.public_root / "alpha" / "todo.md").unlink()

        result = self.run_tool()

        self.assertEqual(result.returncode, 2)
        self.assertIn("Tiedostoa ei löytynyt", result.stderr)
        self.assertTrue(course_dir.is_dir())

    def test_markdown_is_escaped(self) -> None:
        self.write_main_todo(
            [
                (
                    "Vaihe 1 – Runko",
                    [
                        make_task(
                            "HUB-001",
                            "Tehtävä \\| putki & <x>",
                        )
                    ],
                )
            ]
        )
        self.write_course(
            title="Kurssi | putki",
            tasks=[make_task("FEC-001", "Kurssi \\| tehtävä")],
        )

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        dashboard = self.dashboard_path().read_text(encoding="utf-8")
        self.assertIn("Tehtävä \\| putki &amp; &lt;x&gt;", dashboard)
        self.assertIn("[Kurssi \\| putki](kurssit/alpha/index.md)", dashboard)
        self.assertIn("Kurssi \\| tehtävä", dashboard)
        self.assertNotIn("<x>", dashboard)

    def test_multiple_courses_are_sorted_by_id(self) -> None:
        self.write_main_todo(
            [("Vaihe 1 – Runko", [make_task("HUB-001", "Eka")])]
        )
        self.write_course("beta", title="Beta kurssi", tasks=[make_task("B-001", "Eka")])
        self.write_course("alpha", title="Alpha kurssi", tasks=[make_task("A-001", "Eka")])

        result = self.run_tool()

        self.assertEqual(result.returncode, 0, result.stderr)
        dashboard = self.dashboard_path().read_text(encoding="utf-8")
        self.assertLess(dashboard.index("Alpha kurssi"), dashboard.index("Beta kurssi"))


if __name__ == "__main__":
    unittest.main()
