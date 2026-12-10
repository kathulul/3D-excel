"""`brain` command line. Deterministic vault work only; anything needing judgment stays with Claude."""
import argparse
import re
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

from . import loops, raw, safety, vtt, wiki
from .vault import DATE_RE, INDEX, LOG, OUTPUTS, RAW, WIKI, WIKI_DIRS, vault_path

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"
PAGE_TYPES = {"topic": "topics", "person": "people", "project": "projects",
              "decision": "decisions", "meeting": "meetings"}


def _copy_if_absent(src: Path, dst: Path) -> bool:
    if dst.exists():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    return True


def cmd_init(a, root):
    for d in [RAW, *(f"{WIKI}/{w}" for w in WIKI_DIRS), *(f"{OUTPUTS}/{o}" for o in ("approvals", "boss", "briefs"))]:
        (root / d).mkdir(parents=True, exist_ok=True)
    created = [str(dst.relative_to(root)) for src, dst in [
        (TEMPLATES / "CLAUDE.md", root / "CLAUDE.md"),
        (TEMPLATES / "index.md", root / INDEX),
        (TEMPLATES / "log.md", root / LOG),
        *((t, root / "_templates" / t.name) for t in TEMPLATES.glob("*.md") if t.stem in PAGE_TYPES),
    ] if _copy_if_absent(src, dst)]
    if not wiki.last(root, "setup"):
        wiki.log(root, "setup", "vault initialised", a.today)
    print(f"vault: {root}\ncreated: {', '.join(created) or 'nothing (already initialised)'}")


def cmd_new(a, root):
    title = re.sub(r'[\\/:*?"<>|#^\[\]]', "-", a.title).strip()
    path = root / WIKI / PAGE_TYPES[a.type] / f"{title}.md"
    if path.exists():
        print(f"exists: {path.relative_to(root)}")
        return
    tpl = root / "_templates" / f"{a.type}.md"
    text = (tpl if tpl.exists() else TEMPLATES / f"{a.type}.md").read_text(encoding="utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    m = DATE_RE.search(title)  # "2026-03-04 MES vendor" -> content date is March, not today
    day = a.date or (date.fromisoformat(m.group(1)) if m else a.today)
    path.write_text(text.replace("{{title}}", title).replace("{{date}}", day.isoformat()), encoding="utf-8")
    print(f"created: {path.relative_to(root)}")


def cmd_save(a, root):
    body = Path(a.file).read_text(encoding="utf-8") if a.file else sys.stdin.read()
    if a.vtt:
        body = vtt.to_text(body)
    meta = dict(a.meta)
    try:
        path, created, flags = raw.save(root, a.source, a.title, body, a.date or a.today, a.id, meta, a.redact)
    except raw.Blocked as e:
        print(f"NOT SAVED: {e}", file=sys.stderr)
        return 2
    note = f"  [sensitivity: {', '.join(flags)}]" if flags else ""
    print(f"{'saved' if created else 'duplicate'}: {path.relative_to(root)}{note}")


def cmd_pending(a, root):
    files = raw.pending(root)
    print("\n".join(p.relative_to(root).as_posix() for p in files) or "nothing pending")


def cmd_mark(a, root):
    paths = [Path(p) if Path(p).is_absolute() else root / p for p in a.paths]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        print(f"not found: {', '.join(missing)}", file=sys.stderr)
        return 1
    print(f"marked {raw.mark_ingested(root, paths)} file(s) ingested")


def cmd_log(a, root):
    wiki.log(root, a.op, a.title, a.today, a.details)
    print(f"logged: [{a.today}] {a.op} | {a.title}")


def cmd_last(a, root):
    d = wiki.last(root, a.op)
    print(d.isoformat() if d else "never")


def _tag(sensitivity):
    return f"  [{sensitivity.upper()}: do not share]" if sensitivity else ""


def cmd_loops(a, root):
    tasks = [t for t in loops.open_tasks(root)
             if (not a.mine or not t.owner) and (not a.waiting or t.owner) and (not a.overdue or t.overdue(a.today))
             and (not a.who or loops.mentions(t, a.who))]
    for t in tasks:
        flag = "OVERDUE " if t.overdue(a.today) else ""
        print(f"{flag}{t.due or '-'}  {t.owner or 'me'}  {t.text}  ({t.source}){_tag(t.sensitivity)}")
    if not tasks:
        print("no open loops")


def cmd_people(a, root):
    cutoff = a.today - timedelta(days=a.stale)
    rows = sorted(loops.last_contact(root).items(), key=lambda kv: kv[1] or date.min)
    for name, d in rows:
        if not d or d < cutoff:
            print(f"{str(d or 'never'):>10}  {name}")


def cmd_context(a, root):
    hits = loops.context(root, a.name)
    for d, path, lines, tag in hits:
        print(f"{d or '----------'}  {path}{_tag(tag)}")
        for l in lines:
            print(f"    {l[:160]}")
    for t in loops.open_tasks(root):
        if loops.mentions(t, a.name):
            print(f"open loop: {t.text}  ({t.source}){_tag(t.sensitivity)}")
    if not hits:
        print(f"no wiki pages link [[{a.name}]]")


def cmd_lint(a, root):
    problems = wiki.lint(root)
    for kind, items in problems.items():
        print(f"{kind}: {len(items)}")
        for i in items:
            print(f"  {i}")
    return 1 if any(problems.values()) else 0


def cmd_scan(a, root):
    found = safety.scan(Path(a.file).read_text(encoding="utf-8") if a.file else sys.stdin.read())
    for kind, line, excerpt in found["block"]:
        print(f"BLOCK {kind} line {line}: {excerpt}")
    if found["flag"]:
        print(f"FLAG {', '.join(found['flag'])}")
    return 2 if found["block"] else 0


def cmd_vtt(a, root):
    print(vtt.to_text(Path(a.file).read_text(encoding="utf-8")))


def cmd_status(a, root):
    """One-screen health check used at the start of brief/collect/ingest."""
    lc, li = wiki.last(root, "collect"), wiki.last(root, "ingest")
    tasks = loops.open_tasks(root)
    stale = [n for n, d in loops.last_contact(root).items() if not d or d < a.today - timedelta(days=30)]
    ago = lambda d: f"{d} ({(a.today - d).days}d ago)" if d else "never"
    print(f"vault:            {root}")
    print(f"last collect:     {ago(lc)}")
    print(f"last ingest:      {ago(li)}")
    print(f"raw pending:      {len(raw.pending(root))}")
    print(f"my overdue:       {sum(1 for t in tasks if not t.owner and t.overdue(a.today))}")
    print(f"waiting overdue:  {sum(1 for t in tasks if t.owner and t.overdue(a.today))}")
    print(f"people >30d:      {len(stale)}")
    print(f"lint issues:      {sum(len(v) for v in wiki.lint(root).values())}")


def _kv(s):
    key, sep, val = s.partition("=")
    if not sep or not key.strip():
        raise argparse.ArgumentTypeError(f"expected key=value, got {s!r}")
    return key.strip(), val


def build_parser():
    p = argparse.ArgumentParser(prog="brain", description=__doc__)
    p.add_argument("--vault", help="vault folder (default: $SECOND_BRAIN_DIR or ~/SecondBrain)")
    p.add_argument("--today", type=date.fromisoformat, default=date.today(), help=argparse.SUPPRESS)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help_):
        s = sub.add_parser(name, help=help_)
        s.set_defaults(fn=fn)
        return s

    add("init", cmd_init, "create the vault skeleton (never overwrites)")
    s = add("new", cmd_new, "create a wiki page from a template")
    s.add_argument("type", choices=PAGE_TYPES)
    s.add_argument("title")
    s.add_argument("--date", type=date.fromisoformat, help="content date (default: date in title, else today)")
    s = add("save", cmd_save, "capture a source into raw/ (body on stdin or --file)")
    s.add_argument("--source", required=True, help="email | teams | zoom | doc | note ...")
    s.add_argument("--title", required=True)
    s.add_argument("--date", type=date.fromisoformat)
    s.add_argument("--id", default="", help="stable source id (message id, meeting uuid) for dedupe")
    s.add_argument("--meta", action="append", default=[], type=_kv, help="extra frontmatter key=value")
    s.add_argument("--file")
    s.add_argument("--vtt", action="store_true", help="body is a .vtt transcript; flatten it")
    s.add_argument("--redact", action="store_true", help="mask blocked data instead of refusing")
    add("pending", cmd_pending, "raw files not yet ingested")
    s = add("mark-ingested", cmd_mark, "record raw files as compiled into the wiki")
    s.add_argument("paths", nargs="+")
    s = add("log", cmd_log, "append to wiki/log.md")
    s.add_argument("op")
    s.add_argument("title")
    s.add_argument("--details", default="")
    s = add("last", cmd_last, "date of the last log entry for an op")
    s.add_argument("op")
    s = add("loops", cmd_loops, "open tasks across the wiki")
    s.add_argument("--mine", action="store_true")
    s.add_argument("--waiting", action="store_true", help="only tasks owned by others")
    s.add_argument("--overdue", action="store_true")
    s.add_argument("--who", help="only loops that name this person (owner or text)")
    s = add("people", cmd_people, "people not contacted recently")
    s.add_argument("--stale", type=int, default=30, help="days (default 30)")
    s = add("context", cmd_context, "everything the wiki links to a person/project/topic")
    s.add_argument("name")
    add("lint", cmd_lint, "broken links, orphans, pages missing from index")
    s = add("scan", cmd_scan, "safety scan text (stdin or --file)")
    s.add_argument("--file")
    s = add("vtt", cmd_vtt, "flatten a .vtt transcript")
    s.add_argument("file")
    add("status", cmd_status, "one-screen health check")
    return p


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    root = vault_path(a.vault)
    if a.cmd not in ("init", "scan", "vtt") and not (root / "CLAUDE.md").exists():
        print(f"no vault at {root}; run `brain init` first", file=sys.stderr)
        return 1
    try:
        return a.fn(a, root) or 0
    except (FileNotFoundError, IsADirectoryError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
