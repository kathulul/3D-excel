"""Run: python3 -m unittest discover -s second-brain/tests"""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from secondbrain import loops, raw, safety, vtt, wiki  # noqa: E402
from secondbrain.cli import main  # noqa: E402

TODAY = "2026-12-10"


def run(vault, *args, stdin=""):
    out, err = io.StringIO(), io.StringIO()
    old, sys.stdin = sys.stdin, io.StringIO(stdin)
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["--vault", str(vault), "--today", TODAY, *args])
    finally:
        sys.stdin = old
    return code, out.getvalue(), err.getvalue()


class VaultFlow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.v = Path(self.tmp.name) / "brain"
        self.assertEqual(run(self.v, "init")[0], 0)

    def tearDown(self):
        self.tmp.cleanup()

    def test_init_is_idempotent_and_never_overwrites(self):
        (self.v / "CLAUDE.md").write_text("mine")
        code, out, _ = run(self.v, "init")
        self.assertIn("nothing", out)
        self.assertEqual((self.v / "CLAUDE.md").read_text(), "mine")
        self.assertEqual(wiki.last(self.v, "setup"), date(2026, 12, 10))

    def test_commands_require_a_vault(self):
        code, _, err = run(Path(self.tmp.name) / "nope", "status")
        self.assertEqual(code, 1)
        self.assertIn("brain init", err)

    def test_capture_dedupe_pending_ingest_cycle(self):
        args = ("save", "--source", "email", "--title", "Q1 budget approval", "--id", "msg-1", "--meta", "from=CFO")
        code, out, _ = run(self.v, *args, stdin="Please approve the Q1 budget.")
        self.assertEqual(code, 0)
        self.assertIn("saved: raw/2026-12-10/email-q1-budget-approval-", out)
        self.assertIn("duplicate", run(self.v, *args, stdin="changed body, same id")[1])

        rel = run(self.v, "pending")[1].strip()
        self.assertTrue((self.v / rel).read_text().startswith('---\nsource: "email"'))
        self.assertIn('from: "CFO"', (self.v / rel).read_text())
        self.assertEqual(run(self.v, "mark-ingested", rel)[1].strip(), "marked 1 file(s) ingested")
        self.assertEqual(run(self.v, "mark-ingested", rel)[1].strip(), "marked 0 file(s) ingested")
        self.assertEqual(run(self.v, "pending")[1].strip(), "nothing pending")
        self.assertEqual(run(self.v, "mark-ingested", "raw/missing.md")[0], 1)

    def test_phi_is_blocked_unless_redacted(self):
        body = "Patient ID: 4471-A had an AE. SSN 123-45-6789."
        code, out, err = run(self.v, "save", "--source", "email", "--title", "AE", stdin=body)
        self.assertEqual(code, 2)
        self.assertIn("NOT SAVED", err)
        self.assertEqual(raw.pending(self.v), [])

        code, out, _ = run(self.v, "save", "--source", "email", "--title", "AE", "--redact", stdin=body)
        self.assertEqual(code, 0)
        text = raw.pending(self.v)[0].read_text()
        self.assertNotIn("123-45-6789", text)
        self.assertNotIn("4471-A", text)

    def test_mnpi_is_saved_but_tagged(self):
        code, out, _ = run(self.v, "save", "--source", "teams", "--title", "Readout",
                           stdin="Topline results land Thursday, keep tight.")
        self.assertIn("sensitivity: mnpi", out)
        self.assertIn('sensitivity: "mnpi"', raw.pending(self.v)[0].read_text())

    def test_new_page_loops_people_context_lint(self):
        run(self.v, "new", "person", "Jane Doe")
        run(self.v, "new", "person", "Old Contact")
        self.assertIn("exists", run(self.v, "new", "person", "Jane Doe")[1])
        jane = self.v / "wiki/people/Jane Doe.md"
        jane.write_text(jane.read_text().replace("last_contact: 2026-12-10", "last_contact: 2026-10-01"))
        old = self.v / "wiki/people/Old Contact.md"
        old.write_text(old.read_text().replace("last_contact: 2026-12-10", "last_contact:"))

        (self.v / "wiki/meetings/2026-12-08 Roadmap sync.md").write_text(
            "---\ndate: 2026-12-08\n---\n# Roadmap sync\nWith [[Jane Doe]] and [[Ghost Page]].\n"
            "- [ ] Send roadmap deck 📅 2026-12-01\n"
            "- [ ] Vendor shortlist @[[Jane Doe]] 📅 2026-12-20\n"
            "- [x] Done thing 📅 2026-11-01\n")

        tasks = loops.open_tasks(self.v)
        self.assertEqual([(t.owner, str(t.due)) for t in tasks], [("", "2026-12-01"), ("Jane Doe", "2026-12-20")])
        self.assertIn("OVERDUE", run(self.v, "loops", "--mine", "--overdue")[1])
        self.assertNotIn("Vendor", run(self.v, "loops", "--mine")[1])
        self.assertIn("Vendor", run(self.v, "loops", "--waiting")[1])

        self.assertEqual(loops.last_contact(self.v)["Jane Doe"], date(2026, 12, 8))  # meeting beats frontmatter
        stale = run(self.v, "people")[1]
        self.assertIn("Old Contact", stale)
        self.assertNotIn("Jane Doe", stale)

        ctx = run(self.v, "context", "Jane Doe")[1]
        self.assertIn("wiki/meetings/2026-12-08 Roadmap sync.md", ctx)
        self.assertIn("open loop: Vendor shortlist", ctx)

        code, out, _ = run(self.v, "lint")
        self.assertEqual(code, 1)
        self.assertIn("-> [[Ghost Page]]", out)
        self.assertIn("orphans: 2", out)  # meeting page + Old Contact: nothing links to them
        self.assertIn("unindexed: 3", out)

    def test_log_and_status(self):
        run(self.v, "log", "collect", "12 items", "--details", "- email: 10\n- teams: 2")
        self.assertEqual(run(self.v, "last", "collect")[1].strip(), TODAY)
        self.assertEqual(run(self.v, "last", "ingest")[1].strip(), "never")
        self.assertIn("## [2026-12-10] collect | 12 items\n\n- email: 10", (self.v / "wiki/log.md").read_text())
        out = run(self.v, "status")[1]
        self.assertIn("last collect:     2026-12-10 (0d ago)", out)
        self.assertIn("last ingest:      never", out)


class Pure(unittest.TestCase):
    def test_luhn_cards_only(self):
        self.assertTrue(safety.scan("card 4111 1111 1111 1111")["block"])
        self.assertFalse(safety.scan("PO number 1234 5678 9012 3456")["block"])

    def test_clean_exec_text_passes(self):
        found = safety.scan("Approve the FY27 digital ops budget of $4.2M by Friday. Call 2026-12-10.")
        self.assertEqual(found, {"block": [], "flag": []})

    def test_redact_overlapping(self):
        self.assertEqual(safety.redact("MRN 1234567890123"), "[REDACTED]")

    def test_vtt_zoom_and_teams(self):
        zoom = "WEBVTT\n\n1\n00:00:01.000 --> 00:00:03.000\nAna Ruiz: Hello\n\n2\n00:00:03.000 --> 00:00:05.000\nAna Ruiz: team\n\n3\n00:00:05.000 --> 00:00:06.000\nBo Li: Hi"
        self.assertEqual(vtt.to_text(zoom), "Ana Ruiz: Hello team\nBo Li: Hi")
        teams = "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n<v Ana Ruiz>Ship it</v>"
        self.assertEqual(vtt.to_text(teams), "Ana Ruiz: Ship it")


if __name__ == "__main__":
    unittest.main()
