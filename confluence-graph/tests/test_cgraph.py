"""Run: python3 -m unittest discover -s confluence-graph/tests"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from cgraph import graph, store  # noqa: E402
from cgraph.cli import main  # noqa: E402


def run(ws, *args, stdin=""):
    out, err = io.StringIO(), io.StringIO()
    old, sys.stdin = sys.stdin, io.StringIO(stdin)
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["--dir", str(ws), "--today", "2026-12-10", *args])
    finally:
        sys.stdin = old
    return code, out.getvalue(), err.getvalue()


def page(ws, pid, space, title, body="", version=1, **extra):
    meta = {"id": pid, "space": space, "title": title, "version": version, **extra}
    return run(ws, "save", "--meta", json.dumps(meta), stdin=body or f"About {title}.")


class Store(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_versions_and_known(self):
        self.assertIn("saved: pages/CDP/101.md", page(self.ws, "101", "CDP", "Data platform")[1])
        self.assertIn("unchanged", page(self.ws, "101", "CDP", "Data platform")[1])
        self.assertIn("saved", page(self.ws, "101", "CDP", "Data platform", version=2)[1])
        self.assertEqual(run(self.ws, "known", "CDP")[1].strip(), "101 2")

    def test_rejects_bad_input(self):
        self.assertEqual(page(self.ws, "../../etc", "CDP", "x")[0], 1)  # ids become file names
        self.assertEqual(page(self.ws, "1", "C/D", "x")[0], 1)
        code, _, err = run(self.ws, "save", "--meta", json.dumps({"id": "1", "space": "CDP"}), stdin="b")
        self.assertIn("missing meta: title, version", err)
        self.assertEqual(run(self.ws, "save", "--meta", "[1]", stdin="b")[0], 1)

    def test_phi_blocked_mnpi_tagged(self):
        code, _, err = page(self.ws, "7", "CLIN", "Site issue", body="Patient ID: 4471-A withdrew")
        self.assertEqual(code, 2)
        self.assertFalse((self.ws / "pages/CLIN/7.md").exists())
        self.assertIn("[MNPI]", page(self.ws, "8", "CLIN", "Readout plan", body="Topline results due Q1")[1])

    def test_pending_and_relate_follow_versions(self):
        page(self.ws, "1", "A", "Alpha")
        self.assertIn("1 page(s) need extraction", run(self.ws, "pending")[1])
        rel = '{"target": "SAP S/4", "type": "depends_on", "kind": "system", "evidence": "needs SAP", "confidence": 0.9}'
        self.assertIn("1 relation(s)", run(self.ws, "relate", "1", stdin=rel)[1])
        self.assertIn("nothing pending", run(self.ws, "pending")[1])
        page(self.ws, "1", "A", "Alpha", version=2)
        self.assertIn("1 page(s) need extraction", run(self.ws, "pending")[1])
        self.assertIn("0 relation(s)", run(self.ws, "relate", "1", stdin="")[1])

    def test_relate_validates(self):
        page(self.ws, "1", "A", "Alpha")
        self.assertEqual(run(self.ws, "relate", "1", stdin='{"target": "X", "type": "likes"}')[0], 1)
        self.assertEqual(run(self.ws, "relate", "1", stdin="not json")[0], 1)
        self.assertEqual(run(self.ws, "relate", "999", stdin="")[0], 1)
        run(self.ws, "relate", "1", stdin='{"target": "X", "type": "references", "kind": "weird", "confidence": 7}')
        r = store.relations(self.ws, "1")[0]
        self.assertEqual((r["kind"], r["confidence"]), ("other", 1.0))


class Build(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        ws = self.ws = Path(self.tmp.name)
        page(ws, "1", "CDP", "Data Platform Roadmap", team="Data", updated="2025-06-01",
             body="See https://acme.atlassian.net/wiki/spaces/MES/pages/2/x and [[Vendor Policy]].")
        page(ws, "2", "MES", "MES Integration", team="Manufacturing", updated="2026-11-01", parent_id="999")
        page(ws, "3", "PROC", "Vendor Policy", team="Procurement", updated="2024-01-01")
        page(ws, "4", "PROC", "Data Platform Roadmap", team="Procurement", updated="2026-10-01")
        for pid in ("2", "4"):
            run(ws, "relate", pid, stdin='{"target": "data platform roadmap", "type": "depends_on", "kind": "page", "evidence": "relies on the roadmap", "confidence": 0.9}')
        run(ws, "relate", "2", stdin="\n".join([
            '{"target": "Data Platform Roadmap", "type": "depends_on", "kind": "page", "evidence": "relies on the roadmap", "confidence": 0.9}',
            '{"target": "Vendor Policy", "type": "contradicts", "kind": "page", "evidence": "single-source allowed", "confidence": 0.8}',
            '{"target": "SAP S/4", "type": "depends_on", "kind": "system", "evidence": "SAP feeds", "confidence": 0.4}']))
        run(ws, "relate", "3", stdin='{"target": "Data Platform Roadmap", "type": "references", "kind": "page", "evidence": "see roadmap", "confidence": 0.9}')
        self.code, self.out, _ = run(ws, "build")
        self.g = json.loads((ws / "out/graph.json").read_text())

    def tearDown(self):
        self.tmp.cleanup()

    def edges(self, relation):
        return {(l["source"], l["target"]) for l in self.g["links"] if l["relation"] == relation}

    def test_structural_edges(self):
        self.assertIn(("page:1", "page:2"), self.edges("links_to"))  # URL page id
        self.assertIn(("page:1", "page:3"), self.edges("links_to"))  # [[Title]]
        self.assertFalse(self.edges("child_of"))  # parent 999 is outside the crawl
        self.assertIn(("page:1", "space:CDP"), self.edges("in_space"))

    def test_relations_resolve_to_pages_or_entities(self):
        self.assertIn(("page:2", "page:3"), self.edges("contradicts"))
        self.assertIn(("page:2", "system:sap s 4"), self.edges("depends_on"))
        sap = next(l for l in self.g["links"] if l["target"] == "system:sap s 4")
        self.assertEqual(sap["provenance"], "AMBIGUOUS")
        self.assertEqual(next(l for l in self.g["links"] if l["relation"] == "links_to")["provenance"], "EXTRACTED")

    def test_findings_report(self):
        self.assertEqual(self.code, 0)
        report = (self.ws / "out/report.md").read_text()
        self.assertIn("4 pages, 3 spaces", report)
        self.assertIn("Data Platform Roadmap (Data): 3 inbound", report)
        self.assertIn("MES Integration contradicts Vendor Policy", report)
        self.assertIn("Same title in 2 spaces: data platform roadmap", report)
        self.assertIn("Strongest team-to-team links", report)
        self.assertIn("Stale but relied on", report)  # roadmap: 3 inbound, last updated 2025-06-01

    def test_query_and_path(self):
        out = run(self.ws, "query", "vendor policy")[1]
        self.assertIn('← contradicts MES Integration: "single-source allowed"', out)
        out = run(self.ws, "path", "Vendor Policy", "SAP")[1]
        self.assertTrue(out.startswith("Vendor Policy\n"))
        self.assertIn("depends_on (MES Integration → SAP S/4)", out)
        self.assertEqual(run(self.ws, "path", "Vendor Policy", "nothing like this")[0], 1)

    def test_html_embeds_data_safely(self):
        page(self.ws, "9", "X", "Evil </script><script>alert(1)</script>")
        run(self.ws, "build")
        html = (self.ws / "out/graph.html").read_text()
        self.assertNotIn("</script><script>alert", html)
        self.assertIn("<\\/script>", html)
        self.assertIn("const DATA = {", html)


class Vendored(unittest.TestCase):
    def test_safety_matches_second_brain(self):
        ours = (HERE.parents[1] / "scripts/cgraph/safety.py").read_text()
        theirs = HERE.parents[2] / "second-brain/scripts/secondbrain/safety.py"
        if not theirs.exists():
            self.skipTest("second-brain not alongside (skill unzipped alone)")
        # ours = one provenance line + theirs; the provenance line opens the same docstring
        self.assertEqual(ours.split("\n", 1)[1], theirs.read_text()[3:])


if __name__ == "__main__":
    unittest.main()
