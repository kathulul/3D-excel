"""`brain` command line. Deterministic vault work only; anything needing judgment stays with Claude.

Output is terse by design: Claude reads it, and every line costs tokens for every user.
"""
import argparse
import os
import re
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

from . import people, raw, safety, tasks, vtt, wiki
from .vault import DATE_RE, LOG, OUTPUTS, RAW, WIKI, WIKI_DIRS, frontmatter, parse_date, pointer, vault_path

SKILL_DIR = Path(__file__).resolve().parents[2]
TEMPLATES = SKILL_DIR / "templates"
PAGE_TYPES = {"topic": "topics", "person": "people", "project": "projects",
              "decision": "decisions", "meeting": "meetings"}
INGEST_EVERY_DAYS, INGEST_BACKLOG, COLD_DAYS, MILESTONE_DAYS = 2, 40, 30, 90
DUE_TOKEN = re.compile(r"\s*(?:📅|due::?)\s*\d{4}-\d{2}-\d{2}")


def _tag(sensitivity):
    return f"  [{sensitivity.upper()}: do not share]" if sensitivity else ""


def _ago(d, today):
    return f"{d} ({(today - d).days}d)" if d else "never"


def _safe_title(title):
    clean = re.sub(r'[\\/:*?"<>|#^\[\]]', "-", title).strip().strip(".")
    if not clean:
        raise ValueError(f"unusable title: {title!r}")
    return clean


def _new_page(root, kind, title, day):
    """Create a wiki page from its template; returns (path, created). Never overwrites."""
    title = _safe_title(title)
    path = root / WIKI / PAGE_TYPES[kind] / f"{title}.md"
    if path.exists():
        return path, False
    tpl = root / "_templates" / f"{kind}.md"
    text = (tpl if tpl.exists() else TEMPLATES / f"{kind}.md").read_text(encoding="utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("{{title}}", title).replace("{{date}}", day.isoformat()), encoding="utf-8")
    return path, True


# --- setup -------------------------------------------------------------------------------------

def cmd_init(a, root):
    for d in [RAW, *(f"{WIKI}/{w}" for w in WIKI_DIRS), *(f"{OUTPUTS}/{o}" for o in ("approvals", "boss", "briefs"))]:
        (root / d).mkdir(parents=True, exist_ok=True)
    copies = [(TEMPLATES / "CLAUDE.md", root / "CLAUDE.md"), (TEMPLATES / "log.md", root / LOG),
              *((t, root / "_templates" / t.name) for t in TEMPLATES.glob("*.md") if t.stem in PAGE_TYPES)]
    created = [str(dst.relative_to(root)) for src, dst in copies if not dst.exists() and _copy(src, dst)]

    topics = [_safe_title(t) for t in (a.topics or "").split(";") if t.strip()]
    schema = root / "CLAUDE.md"
    text = schema.read_text(encoding="utf-8")
    for key in ("name", "role", "company", "boss"):
        if getattr(a, key):
            text = text.replace("{{" + key + "}}", getattr(a, key))
    new_topics = [t for t in topics if f"[[{t}]]" not in text]
    if new_topics:
        bullets = "\n".join(f"- [[{t}]]" for t in new_topics)
        # first run fills the placeholder; later runs append under the same heading
        text = text.replace("{{topics}}", bullets) if "{{topics}}" in text else \
            re.sub(r"(## Responsibility areas[^\n]*\n(?:[^#\n][^\n]*\n)*)", lambda m: m.group(1).rstrip("\n") + "\n" + bullets + "\n", text, 1)
    schema.write_text(text, encoding="utf-8")
    pointer().write_text(str(root.resolve()), encoding="utf-8")
    for t in topics:
        _new_page(root, "topic", t, a.today)
    if a.boss:
        _new_page(root, "person", a.boss, a.today)
    wiki.build_index(root)
    if not wiki.last(root, "setup"):
        wiki.log(root, "setup", "vault initialised", a.today)
    todo = sorted(set(re.findall(r"\{\{(\w+)\}\}", text)))
    print(f"vault: {root.resolve()}")
    print(f"created: {', '.join(created) or 'nothing new'}; topics: {len(topics)}")
    print(f"still to fill in CLAUDE.md: {', '.join(todo)}" if todo else "profile complete")


def _copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    return True


def cmd_doctor(a, root):
    soft = {"in OneDrive (backup, stays in tenant)", "collected in last 3 days"}
    checks = [("python >= 3.10", sys.version_info >= (3, 10), sys.version.split()[0])]
    exists = (root / "CLAUDE.md").exists()
    checks.append(("vault", exists, str(root) if exists else f"none at {root}: run `brain init`"))
    if exists:
        checks.append(("vault writable", os.access(root, os.W_OK), ""))
        todo = sorted(set(re.findall(r"\{\{(\w+)\}\}", (root / "CLAUDE.md").read_text(encoding="utf-8"))))
        checks.append(("profile filled", not todo, f"missing: {', '.join(todo)}" if todo else ""))
        checks.append(("in OneDrive (backup, stays in tenant)", "onedrive" in str(root).lower(), "recommended, not required"))
        n = sum(len(v) for v in wiki.lint(root).values())
        checks.append(("wiki lint", n == 0, f"{n} issues: run `brain lint`" if n else ""))
        lc = wiki.last(root, "collect")
        checks.append(("collected in last 3 days", bool(lc and (a.today - lc).days <= 3), _ago(lc, a.today)))
    for name, ok, note in checks:
        level = "ok  " if ok else ("note" if name in soft else "FIX ")
        print(f"{level}  {name}{'  ' + note if note else ''}")
    hard = {"python >= 3.10", "vault", "vault writable"}
    return 1 if any(not ok and name in hard for name, ok, _ in checks) else 0


def cmd_help(a, root):
    print((SKILL_DIR / "references" / "help.md").read_text(encoding="utf-8").strip())


# --- capture -----------------------------------------------------------------------------------

def cmd_save(a, root):
    body = Path(a.file).read_text(encoding="utf-8") if a.file else sys.stdin.read()
    if a.vtt:
        body = vtt.to_text(body)
    try:
        path, created, flags = raw.save(root, a.source, a.title, body, a.date or a.today, a.id, dict(a.meta), a.redact)
    except raw.Blocked as e:
        print(f"NOT SAVED: {e}", file=sys.stderr)
        return 2
    print(f"{'saved' if created else 'duplicate'}: {path.relative_to(root)}{_tag(', '.join(flags))}")


def cmd_pending(a, root):
    files = raw.pending(root)
    if not files:
        print("nothing pending")
    for p in files:
        rel = p.relative_to(root).as_posix()
        if not a.brief:
            print(rel)
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        fm = frontmatter(text)
        extras = " | ".join(f"{k}={fm[k]}" for k in ("from", "topics", "relevance", "sensitivity") if fm.get(k))
        print(f"{rel} | {fm.get('title', '')} | {len(text)}c" + (f" | {extras}" if extras else ""))


def cmd_mark_ingested(a, root):
    paths = [Path(p) if Path(p).is_absolute() else root / p for p in a.paths]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        print(f"not found: {', '.join(missing)}", file=sys.stderr)
        return 1
    print(f"marked {raw.mark_ingested(root, paths)} file(s) ingested")


# --- wiki --------------------------------------------------------------------------------------

def cmd_new(a, root):
    m = DATE_RE.search(a.title)  # "2026-03-04 MES vendor" -> content date is March, not today
    path, created = _new_page(root, a.type, a.title, a.date or (date.fromisoformat(m.group(1)) if m else a.today))
    print(f"{'created' if created else 'exists'}: {path.relative_to(root)}")


def cmd_index(a, root):
    print(f"index: {wiki.build_index(root)} pages")


def cmd_log(a, root):
    wiki.log(root, a.op, a.title, a.today, a.details)
    print(f"logged: [{a.today}] {a.op} | {a.title}")


def cmd_last(a, root):
    d = wiki.last(root, a.op)
    print(d.isoformat() if d else "never")


def cmd_recent(a, root):
    """Last N log entries with their details; replaces grep/tail so it works on Windows too."""
    text = (root / LOG).read_text(encoding="utf-8") if (root / LOG).exists() else ""
    entries = ["## [" + e for e in text.split("\n## [")[1:]]
    if a.op:
        entries = [e for e in entries if wiki.LOG_RE.match(e) and wiki.LOG_RE.match(e).group(2) == a.op]
    print("\n".join(e.strip() for e in entries[-a.n:]) or "no entries")


def cmd_lint(a, root):
    problems = wiki.lint(root)
    for kind, items in problems.items():
        print(f"{kind}: {len(items)}")
        for i in items:
            print(f"  {i}")
    return 1 if any(problems.values()) else 0


# --- read --------------------------------------------------------------------------------------

def _task_line(t, today):
    flag = "OVERDUE " if t.overdue(today) else ""
    who = f"{t.owner}: " if t.owner else ""
    return f"{flag}{t.due or '-'}  {who}{DUE_TOKEN.sub('', t.text)}  ({t.source}){_tag(t.sensitivity)}"


def milestones(root):
    """(date, name) rows from CLAUDE.md's Milestones table: readouts, submissions, PDUFA, go-lives."""
    text = (root / "CLAUDE.md").read_text(encoding="utf-8")
    sec = text.split("## Milestones", 1)[1].split("\n## ", 1)[0] if "## Milestones" in text else ""
    rows = []
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        d = parse_date(cells[1]) if len(cells) > 1 and DATE_RE.fullmatch(cells[1]) else None
        if d:
            rows.append((d, cells[0]))
    return sorted(rows)


def cmd_loops(a, root):
    found = [t for t in tasks.open_tasks(root)
             if (not a.mine or not t.owner) and (not a.waiting or t.owner) and (not a.overdue or t.overdue(a.today))
             and (not a.who or tasks.mentions(t, a.who))]
    print("\n".join(_task_line(t, a.today) for t in found) or "no open loops")


def cmd_people(a, root):
    cutoff = a.today - timedelta(days=a.stale)
    for name, d in sorted(people.last_contact(root).items(), key=lambda kv: kv[1] or date.min):
        if not d or d < cutoff:
            print(f"{str(d or 'never'):>10}  {name}")


def cmd_context(a, root):
    hits = people.context(root, a.name)
    for d, path, lines, tag in hits:
        print(f"{d or '----------'}  {path}{_tag(tag)}")
        for l in lines:
            print(f"    {l[:160]}")
    for t in tasks.open_tasks(root):
        if tasks.mentions(t, a.name):
            print(f"open loop: {t.text}  ({t.source}){_tag(t.sensitivity)}")
    if not hits:
        print(f"no wiki pages link [[{a.name}]]")


def cmd_today(a, root):
    """Everything the morning brief and evening run need, in one call."""
    t = a.today
    last = {op: wiki.last(root, op) for op in ("collect", "ingest", "review")}
    pending = len(raw.pending(root))
    li = last["ingest"]
    ingest_due = pending > 0 and (not li or (t - li).days >= INGEST_EVERY_DAYS or pending >= INGEST_BACKLOG)
    lr = last["review"]
    review_due = t.weekday() >= 4 and (not lr or (t - lr).days >= 6)
    open_ = tasks.open_tasks(root)
    mine = [x for x in open_ if not x.owner]
    groups = [
        ("my overdue", [x for x in mine if x.overdue(t)]),
        ("mine due in 7d", [x for x in mine if x.due and t <= x.due <= t + timedelta(days=7)]),
        ("waiting overdue", [x for x in open_ if x.owner and x.overdue(t)]),
    ]
    cold = sorted((d, n) for n, d in people.last_contact(root).items() if d and (t - d).days > COLD_DAYS)
    soon = [(d, n) for d, n in milestones(root) if t <= d <= t + timedelta(days=MILESTONE_DAYS)]

    print(f"{t:%a %d %b %Y}  vault {root}")
    print("runs: " + ", ".join(f"{op} {_ago(d, t)}" for op, d in last.items()))
    print(f"due: ingest {'yes' if ingest_due else 'no'} ({pending} pending), review {'yes' if review_due else 'no'}")
    for label, items in groups:
        if not items:
            continue
        print(f"{label} ({len(items)})")
        for x in items:
            print(f"  {_task_line(x, t)}")
    if cold:
        print(f"cold >{COLD_DAYS}d ({len(cold)}): " + ", ".join(f"{n} ({d})" for d, n in cold[:5]))
    if soon:
        print("milestones: " + ", ".join(f"{n} {d:%d %b} ({(d - t).days}d)" for d, n in soon))
    print(f"lint: {sum(len(v) for v in wiki.lint(root).values())}")


# --- utilities ---------------------------------------------------------------------------------

def cmd_scan(a, root):
    found = safety.scan(Path(a.file).read_text(encoding="utf-8") if a.file else sys.stdin.read())
    for kind, line, _ in found["block"]:
        print(f"BLOCK {kind} line {line}")  # no excerpt: the transcript must not carry the PHI either
    if found["flag"]:
        print(f"FLAG {', '.join(found['flag'])}")
    return 2 if found["block"] else 0


def cmd_vtt(a, root):
    print(vtt.to_text(Path(a.file).read_text(encoding="utf-8")))


def _kv(s):
    key, sep, val = s.partition("=")
    if not sep or not key.strip():
        raise argparse.ArgumentTypeError(f"expected key=value, got {s!r}")
    return key.strip(), val


def build_parser():
    p = argparse.ArgumentParser(prog="brain", description="Second Brain vault tool. Run `brain help` for capabilities.")
    p.add_argument("--vault", help="vault folder (default: $SECOND_BRAIN_DIR or ~/SecondBrain)")
    p.add_argument("--today", type=date.fromisoformat, default=date.today(), help=argparse.SUPPRESS)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help_):
        s = sub.add_parser(name, help=help_)
        s.set_defaults(fn=fn)
        return s

    s = add("init", cmd_init, "create or complete the vault (never overwrites pages)")
    for flag in ("name", "role", "company", "boss"):
        s.add_argument(f"--{flag}")
    s.add_argument("--topics", help='responsibility areas, ";"-separated')
    add("doctor", cmd_doctor, "install and vault health check")
    add("help", cmd_help, "what you can ask for")

    s = add("save", cmd_save, "capture a source into raw/ (body on stdin or --file)")
    s.add_argument("--source", required=True, help="email | teams | zoom | teams-meeting | doc | jira | confluence | note")
    s.add_argument("--title", required=True)
    s.add_argument("--date", type=date.fromisoformat)
    s.add_argument("--id", default="", help="stable source id (message id, meeting uuid) for dedupe")
    s.add_argument("--meta", action="append", default=[], type=_kv, help="extra frontmatter key=value")
    s.add_argument("--file")
    s.add_argument("--vtt", action="store_true", help="body is a .vtt transcript; flatten it")
    s.add_argument("--redact", action="store_true", help="user-approved only: mask blocked data instead of refusing")
    s = add("pending", cmd_pending, "raw files not yet ingested")
    s.add_argument("--brief", action="store_true", help="one line per file: title, size, sender, topics (no bodies)")
    s = add("mark-ingested", cmd_mark_ingested, "record raw files as compiled into the wiki")
    s.add_argument("paths", nargs="+")

    s = add("new", cmd_new, "create a wiki page from a template")
    s.add_argument("type", choices=PAGE_TYPES)
    s.add_argument("title")
    s.add_argument("--date", type=date.fromisoformat, help="content date (default: date in title, else today)")
    add("index", cmd_index, "regenerate wiki/index.md from page summaries")
    s = add("log", cmd_log, "append to wiki/log.md")
    s.add_argument("op")
    s.add_argument("title")
    s.add_argument("--details", default="")
    s = add("last", cmd_last, "date of the last log entry for an op")
    s.add_argument("op")
    add("lint", cmd_lint, "broken links, orphans, pages missing from index")
    s = add("recent", cmd_recent, "last log entries with details")
    s.add_argument("--op")
    s.add_argument("-n", type=int, default=10)

    add("today", cmd_today, "one call: runs due, overdue, due soon, waiting, cold contacts, milestones")
    s = add("loops", cmd_loops, "open tasks across the wiki")
    s.add_argument("--mine", action="store_true")
    s.add_argument("--waiting", action="store_true", help="only tasks owned by others")
    s.add_argument("--overdue", action="store_true")
    s.add_argument("--who", help="only loops that name this person (owner or text)")
    s = add("people", cmd_people, "people not contacted recently")
    s.add_argument("--stale", type=int, default=COLD_DAYS, help=f"days (default {COLD_DAYS})")
    s = add("context", cmd_context, "everything the wiki links to a person/project/topic")
    s.add_argument("name")

    s = add("scan", cmd_scan, "safety scan text (stdin or --file)")
    s.add_argument("--file")
    s = add("vtt", cmd_vtt, "flatten a .vtt transcript")
    s.add_argument("file")
    return p


NO_VAULT_NEEDED = {"init", "doctor", "help", "scan", "vtt"}


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    root = vault_path(a.vault)
    if a.cmd not in NO_VAULT_NEEDED and not (root / "CLAUDE.md").exists():
        print(f"no vault at {root}; run `brain init` first", file=sys.stderr)
        return 1
    try:
        return a.fn(a, root) or 0
    except (FileNotFoundError, IsADirectoryError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
