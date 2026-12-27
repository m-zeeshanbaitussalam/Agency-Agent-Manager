import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agency_mgr.catalog import detect_overlaps, lint_agent, parse_frontmatter, scaffold_agent, scan_catalog, search_agents


class AgencyMgrTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_scaffold_scan_search_and_lint(self):
        out = self.root / "engineering" / "embedded-specialist.md"
        scaffold_agent("Embedded Specialist", "engineering", "Firmware and RTOS debugging expert.", out)
        agents = scan_catalog(self.root)
        self.assertEqual(len(agents), 1)
        self.assertEqual(agents[0].division, "engineering")
        self.assertEqual(len(search_agents(agents, query="rtos")), 1)
        self.assertEqual(len(search_agents(agents, query="marketing")), 0)

        meta, body = parse_frontmatter(out.read_text(encoding="utf-8"))
        self.assertEqual(meta["name"], "Embedded Specialist")
        self.assertNotIn("missing_required:name", lint_agent(meta, body))

    def test_overlap_detection(self):
        out = self.root / "engineering" / "code-reviewer.md"
        scaffold_agent("Code Reviewer", "engineering", "Reviews pull requests thoroughly.", out)
        installed = self.root / "installed"
        installed.mkdir()
        (installed / "code-reviewer").mkdir()
        agents = scan_catalog(self.root)
        overlaps = detect_overlaps(agents, [installed])
        self.assertEqual(len(overlaps), 1)


if __name__ == "__main__":
    unittest.main()
