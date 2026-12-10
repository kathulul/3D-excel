"""Run: python3 -m unittest discover -s second-brain/tests"""
import io
import re
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from secondbrain import people, raw, safety, tasks, vtt, wiki  # noqa: E402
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


class VaultCase(unittest.TestCase):
    """Fresh initialised vault per test."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self._home = os.environ.get("HOME")
        os.environ["HOME"] = self.tmp.name  # init writes ~/.second-brain; never touch the real home
        self.v = Path(self.tmp.name) / "brain"
        self.assertEqual(run(self.v, "init")[0], 0)

    def tearDown(self):
        os.environ["HOME"] = self._home or ""
        self.tmp.cleanup()


class VaultFlow(VaultCase):
    def test_init_is_idempotent_and_never_overwrites(self):
        (self.v / "CLAUDE.md").write_text("mine")
        code, out, _ = run(self.v, "init")
        self.assertIn("nothing", out)
        self.assertEqual((self.v / "CLAUDE.md").read_text(), "mine")
        self.assertEqual(wiki.last(self.v, "setup"), date(2026, 12, 10))

    def test_commands_require_a_vault(self):
        code, _, err = run(Path(self.tmp.name) / "nope", "today")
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
        self.assertEqual(code, 3)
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
        self.assertIn("[MNPI: do not share]", out)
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

        found = tasks.open_tasks(self.v)
        self.assertEqual([(t.owner, str(t.due)) for t in found], [("", "2026-12-01"), ("Jane Doe", "2026-12-20")])
        self.assertIn("OVERDUE", run(self.v, "loops", "--mine", "--overdue")[1])
        self.assertNotIn("Vendor", run(self.v, "loops", "--mine")[1])
        self.assertIn("Vendor", run(self.v, "loops", "--waiting")[1])

        self.assertEqual(people.last_contact(self.v)["Jane Doe"], date(2026, 12, 8))  # meeting beats frontmatter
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

    def test_log_and_today(self):
        run(self.v, "log", "collect", "12 items", "--details", "- email: 10\n- teams: 2")
        self.assertEqual(run(self.v, "last", "collect")[1].strip(), TODAY)
        self.assertEqual(run(self.v, "last", "ingest")[1].strip(), "never")
        self.assertIn("## [2026-12-10] collect | 12 items\n\n- email: 10", (self.v / "wiki/log.md").read_text())
        out = run(self.v, "today")[1]
        self.assertIn("runs: morning never, collect 2026-12-10 (0d), ingest never, review never", out)
        self.assertIn("due: ingest no (0 pending), review no", out)  # 2026-12-10 is a Thursday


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


class Regressions(VaultCase):
    """Bugs found by the end-to-end QA dry run."""

    def test_redact_masks_whole_phi_values(self):
        for body, leak in [("Patient name: John Smith, DOB: 03/14/1961", "Smith"),
                           ("Patient name: John Smith, DOB: 03/14/1961", "1961"),
                           ("Pt ID 12345 seen", "12345"), ("patient #12345", "12345"),
                           ("Subject 1001-003 withdrew", "1001-003"), ("SSN 512 44 9087", "9087"),
                           ("D.O.B. 03/14/1961", "1961")]:
            self.assertTrue(safety.scan(body)["block"], body)
            self.assertNotIn(leak, safety.redact(body), body)
        self.assertFalse(safety.scan("Subject: Q1 budget approval")["block"])
        _, _, err = run(self.v, "save", "--source", "email", "--title", "x", stdin="Pt ID 12345")
        self.assertNotIn("--redact", err)  # never coach the agent into working around a block

    def test_mnpi_variants_flagged_and_kept_out_of_filenames(self):
        for s in ("top line results", "Phase 3 readout", "interim analysis", "DSMB"):
            self.assertEqual(safety.scan(s)["flag"], ["mnpi"], s)
        out = run(self.v, "save", "--source", "email", "--title", "Phase 3 readout date", stdin="x")[1]
        self.assertIn("email-sensitive-", out)
        self.assertNotIn("readout", out.split("[")[0])

    def test_sensitivity_marker_survives_into_loops_and_context(self):
        (self.v / "wiki/topics/Readout.md").write_text(
            "---\nsensitivity: mnpi\n---\n# Readout\nWith [[Priya Raman]].\n- [ ] Prep board note for Priya 📅 2026-12-12\n")
        self.assertIn("[MNPI: do not share]", run(self.v, "loops", "--who", "Priya Raman")[1])
        ctx = run(self.v, "context", "Priya Raman")[1]
        self.assertIn("wiki/topics/Readout.md  [MNPI", ctx)
        self.assertIn("open loop: Prep board note for Priya", ctx)  # first-name match

    def test_people_prints_dates(self):
        run(self.v, "new", "person", "Dev Patel", "--date", "2026-10-01")
        p = self.v / "wiki/people/Dev Patel.md"
        p.write_text(p.read_text().replace("last_contact:", "last_contact: 2026-10-01"))
        self.assertIn("2026-10-01  Dev Patel", run(self.v, "people")[1])

    def test_fresh_pages_and_path_citations_lint_clean(self):
        for kind in ("topic", "person", "project", "decision", "meeting"):
            run(self.v, "new", kind, f"Sample {kind}")
        run(self.v, "save", "--source", "email", "--title", "Budget", stdin="ok")
        raw_rel = run(self.v, "pending")[1].strip().removesuffix(".md")
        self.assertEqual(run(self.v, "index")[1].strip(), "index: 5 pages")
        t = self.v / "wiki/topics/Sample topic.md"
        t.write_text(t.read_text() + f"\nSee [[{raw_rel}]] and [[decisions/Sample decision]].\n")
        code, out, _ = run(self.v, "lint")
        self.assertIn("broken: 0", out)
        self.assertIn("unindexed: 0", out)
        self.assertIn("orphans: 0", out)  # index links count as inbound
        self.assertEqual(code, 0)

    def test_new_takes_content_date_from_title_and_people_start_never(self):
        run(self.v, "new", "decision", "2026-03-04 MES vendor")
        self.assertIn("date: 2026-03-04", (self.v / "wiki/decisions/2026-03-04 MES vendor.md").read_text())
        run(self.v, "new", "person", "New Person")
        self.assertIn("never  New Person", run(self.v, "people")[1])

    def test_email_address_is_not_an_owner(self):
        (self.v / "wiki/topics/T.md").write_text("- [ ] Email lena.vogt@halcyon.example the deck\n- [ ] Draft @Lena\n")
        self.assertEqual({t.text.split()[0]: t.owner for t in tasks.open_tasks(self.v)}, {"Email": "", "Draft": "Lena"})

    def test_bad_input_fails_cleanly(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            run(self.v, "save", "--source", "x", "--title", "y", "--meta", "topics")
        code, _, err = run(self.v, "save", "--source", "x", "--title", "y", "--file", "/nope.txt")
        self.assertEqual((code, err.startswith("error:")), (1, True))
        run(self.v, "save", "--source", "x", "--title", "y", "--meta", "note=line1\nline2", stdin="b")
        self.assertIn('note: "line1 line2"', raw.pending(self.v)[0].read_text())

    def test_vtt_note_blocks_and_class_tags(self):
        src = ("WEBVTT\n\nNOTE\nsecret speaker notes\nmore\n\n00:00:01.000 --> 00:00:02.000\n"
               "<v.loud Ana Ruiz><c>Ship</c> it</v>\n")
        self.assertEqual(vtt.to_text(src), "Ana Ruiz: Ship it")



class Packaging(unittest.TestCase):
    def test_skill_frontmatter_meets_claude_ai_limits(self):
        skill = (Path(__file__).resolve().parents[1] / "SKILL.md").read_text()
        head = skill.split("---")[1]
        self.assertIn("name: second-brain", head)  # must match the folder name
        desc = head.split("description:", 1)[1].strip()
        self.assertTrue(desc.startswith('"') and desc.endswith('"'), "quote it: a bare ': ' breaks YAML")
        self.assertLessEqual(len(desc.strip('"')), 200)


class V2(VaultCase):
    """Setup, help, doctor, index, today, pending --brief."""

    def test_init_flags_fill_profile_and_create_topics(self):
        code, out, _ = run(self.v, "init", "--name", "Kim Lee", "--role", "VP Digital Ops", "--company", "Acme Pharma",
                           "--boss", "Priya Raman", "--topics", "AI Governance; Clinical Data Platform")
        self.assertIn("profile complete", out)
        schema = (self.v / "CLAUDE.md").read_text()
        self.assertNotIn("{{", schema)
        self.assertIn("- [[AI Governance]]", schema)
        for page in ("topics/AI Governance.md", "topics/Clinical Data Platform.md", "people/Priya Raman.md"):
            self.assertTrue((self.v / "wiki" / page).exists(), page)
        self.assertIn("[[Priya Raman]]", (self.v / "wiki/index.md").read_text())
        self.assertIn("broken: 0", run(self.v, "lint")[1])

    def test_partial_init_reports_missing_fields_and_doctor_flags_them(self):
        self.assertIn("still to fill in CLAUDE.md: boss, company, name, role, topics", run(self.v, "init", "--topics", "")[1])
        code, out, _ = run(self.v, "doctor")
        self.assertEqual(code, 0)  # soft issues only
        self.assertIn("FIX   profile filled  missing: boss", out)
        self.assertIn("note  collected in last 3 days", out)
        self.assertIn("ok    vault writable", out)
        code, out, _ = run(Path(self.tmp.name) / "none", "doctor")
        self.assertEqual(code, 1)
        self.assertIn("run `brain init`", out)

    def test_help_needs_no_vault(self):
        code, out, _ = run(Path(self.tmp.name) / "none", "help")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("Second Brain\n"))

    def test_index_uses_summaries_newest_decisions_first(self):
        run(self.v, "new", "decision", "2026-01-05 Old call")
        run(self.v, "new", "decision", "2026-11-05 New call")
        p = self.v / "wiki/decisions/2026-11-05 New call.md"
        p.write_text(p.read_text().replace("summary:", "summary: Pick vendor B for MES"))
        run(self.v, "index")
        idx = (self.v / "wiki/index.md").read_text()
        self.assertIn("- [[2026-11-05 New call]]: Pick vendor B for MES", idx)
        self.assertLess(idx.index("New call"), idx.index("Old call"))

    def test_today_due_logic_and_groups(self):
        (self.v / "wiki/topics/T.md").write_text("- [ ] Late 📅 2026-12-01\n- [ ] Soon 📅 2026-12-15\n- [ ] Theirs @Bo 📅 2026-12-02\n")
        run(self.v, "save", "--source", "email", "--title", "x", stdin="y")
        out = run(self.v, "--today", "2026-12-11", "today")[1]  # Friday, never ingested or reviewed
        self.assertIn("due: ingest yes (1 pending), review yes", out)
        self.assertIn("my overdue (1)", out)
        self.assertIn("mine due in 7d (1)", out)
        self.assertIn("waiting overdue (1)", out)
        run(self.v, "log", "ingest", "x")
        self.assertIn("due: ingest no", run(self.v, "today")[1])

    def test_pending_brief_shows_metadata_not_body(self):
        run(self.v, "save", "--source", "email", "--title", "Budget ask", "--meta", "from=CFO", stdin="SECRET BODY TEXT")
        out = run(self.v, "pending", "--brief")[1]
        self.assertIn("| Budget ask |", out)
        self.assertIn("from=CFO", out)
        self.assertNotIn("SECRET BODY", out)



class AuditV2(VaultCase):
    """Findings from the independent v2 audit."""

    def test_pointer_lets_scheduled_runs_find_the_vault(self):
        os.environ.pop("SECOND_BRAIN_DIR", None)
        code, out, _ = run_no_vault_flag("today")
        self.assertEqual(code, 0, out)
        self.assertIn(str(self.v.resolve()), out)

    def test_phi_in_metadata_or_id_is_blocked(self):
        code, _, _ = run(self.v, "save", "--source", "email", "--title", "x", "--meta", "from=Patient name: Robert Alvarez", stdin="b")
        self.assertEqual(code, 3)
        code, _, _ = run(self.v, "save", "--source", "email", "--title", "x", "--id", "MRN 1234567", stdin="b")
        self.assertEqual(code, 3)

    def test_clinops_language_is_not_blocked(self):
        for s in ("patient numbers are below plan", "subject not to exceed $2M", "Patient identification strategy",
                  "PO 5100000000000008", "enrolment at 412 patients"):
            self.assertEqual(safety.scan(s)["block"], [], s)

    def test_empty_body_is_refused(self):
        code, _, err = run(self.v, "save", "--source", "email", "--title", "x", "--id", "m1", stdin="  ")
        self.assertEqual(code, 1)
        self.assertIn("empty body", err)
        self.assertIn("saved", run(self.v, "save", "--source", "email", "--title", "x", "--id", "m1", stdin="real")[1])

    def test_teams_cue_ids_dropped(self):
        src = "WEBVTT\n\n6f1c-uuid/12-0\n00:00:01.000 --> 00:00:02.000\n<v Ana>Go</v>\n"
        self.assertEqual(vtt.to_text(src), "Ana: Go")

    def test_rerun_init_appends_topics_and_rejects_bad_titles(self):
        run(self.v, "init", "--topics", "A")
        run(self.v, "init", "--topics", "A; B")
        schema = (self.v / "CLAUDE.md").read_text()
        self.assertEqual(schema.count("- [[A]]"), 1)
        self.assertIn("- [[B]]", schema)
        self.assertEqual(run(self.v, "new", "topic", "..")[0], 1)

    def test_context_includes_page_and_skips_index_and_log(self):
        run(self.v, "new", "topic", "CRO Oversight")
        run(self.v, "index")
        out = run(self.v, "context", "CRO Oversight")[1]
        self.assertIn("wiki/topics/CRO Oversight.md", out)
        self.assertNotIn("index.md", out)

    def test_catch_up_after_time_away(self):
        run(self.v, "log", "morning", "x")
        self.assertNotIn("catch-up", run(self.v, "--today", "2026-12-14", "today")[1])  # a weekend is not time away
        self.assertIn("catch-up: last morning 2026-12-10 (7d ago)", run(self.v, "--today", "2026-12-17", "today")[1])

    def test_every_doc_link_resolves(self):
        skill = Path(__file__).resolve().parents[1]
        for md in skill.rglob("*.md"):
            for target in re.findall(r"\]\(([^)#]+\.md)\)", md.read_text()):
                self.assertTrue((md.parent / target).exists(), f"{md.relative_to(skill)} -> {target}")

    def test_today_is_terse(self):
        (self.v / "wiki/topics/T.md").write_text("- [ ] Mine 📅 2026-12-01\n")
        out = run(self.v, "today")[1]
        self.assertIn("OVERDUE 2026-12-01  Mine  (wiki/topics/T.md)", out)  # date once, no "me"
        self.assertNotIn("cold", out)

    def test_blocked_save_never_echoes_phi_and_recent_shows_details(self):
        code, out, err = run(self.v, "save", "--source", "email", "--title", "x", stdin="SSN 123-45-6789")
        self.assertEqual(code, 3)
        self.assertNotIn("6789", out + err)
        run(self.v, "log", "ingest", "3 sources", "--details", "[[A]]")
        self.assertIn("[[A]]", run(self.v, "recent", "--op", "ingest")[1])


def run_no_vault_flag(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(["--today", TODAY, *args])
    return code, out.getvalue(), err.getvalue()


if __name__ == "__main__":
    unittest.main()
