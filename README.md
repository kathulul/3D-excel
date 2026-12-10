# Executive skills for Claude

Two independent skills, each one job done well. Build both zips with `./tools/build-zip.sh`.

| Skill | Job |
|---|---|
| [second-brain](second-brain/SKILL.md) | Your work world in one wiki; the day handed to you each morning |
| [confluence-graph](confluence-graph/SKILL.md) | A map of how Confluence pages, teams and systems relate, over time |

# Second Brain

A Claude skill that builds and maintains a personal knowledge base from **Outlook, Teams, SharePoint/OneDrive and Zoom AI
summaries**, so you can ask it anything about your areas and get an expert answer with sources. It also handles two daily chores:
**drafting replies to approval requests** and **getting your boss's asks half done**.

It's modelled on a tech executive's setup (a daily capture skill feeding a Karpathy-style LLM wiki, read in Obsidian) and adapted
for a pharma digital strategy and operations role.

```
 Outlook · Teams · SharePoint · Zoom        (Claude's connectors, detected at runtime, with fallbacks)
                 │  collect (daily)  ── safety scan: PHI/credentials blocked, MNPI/privileged tagged
                 ▼
            raw/YYYY-MM-DD/                  immutable, deduplicated captures
                 │  ingest (every other day)
                 ▼
            wiki/  topics · people · projects · decisions · meetings · index.md · log.md
                 │
     ask · brief · approvals · boss · review · graph      →  outputs/ (drafts only, you press send)
```

## Install

| Where | How |
|---|---|
| Claude Code | `cp -r second-brain ~/.claude/skills/` (or symlink it) |
| claude.ai / Cowork / Desktop | `./tools/build-zip.sh` (tests, then `dist/second-brain.zip`), then go to Settings → Capabilities → Skills → Upload. To roll out to a team, share the zip and [INSTALL.md](INSTALL.md). |

Then connect **Microsoft 365** and **Zoom for Claude**, and say "set up my second brain". Say "help" to see everything it does.

## Use

Two scheduled runs do the daily work: **morning** (approvals, boss asks, meeting prep and recaps, replies and nudges, run in parallel; a catch-up after time off) and **evening** (capture, wiki update when due, prep
for tomorrow, and the review on Fridays). On demand: "prep me for…", "what did we decide on…", "what am I waiting on". The full list is in [`references/help.md`](second-brain/references/help.md).

## Layout

```
second-brain/
  SKILL.md                  router + rules that apply to every workflow
  references/connectors.md  capability-based connector detection + fallbacks
  references/workflows/     setup · morning · evening · collect · ingest · ask · approvals · boss · brief · review · graph
  references/style.md       output rules: bottom line first, no filler, no AI tells
  references/scheduling.md
  templates/                vault CLAUDE.md (schema + profile) and page templates (Obsidian-compatible)
  scripts/brain.py          stdlib CLI: init · doctor · help · today · save · pending · mark-ingested · new · index · log · last · lint · loops · people · context · scan · vtt
  scripts/secondbrain/      vault · raw · wiki · tasks · people · safety · vtt · cli
  tools/build-zip.sh        tested release zip
  tests/                    python3 -m unittest discover -s second-brain/tests
```

Design decisions are logged in [DECISIONS.md](DECISIONS.md).

# Confluence Graph

Say "map Confluence <spaces>". Claude crawls only changed pages, extracts relationships with a quoted evidence line (references, depends on, owned by,
implements, decides, supersedes, duplicates, contradicts), and builds:
- `out/graph.html`: one offline file. 2D or 3D, pages or teams view, a time axis (older left, newer right), an as-of slider, search, and an evidence panel per node.
- `out/report.md`: the most referenced pages, cross-team bridges, stale pages people still rely on, conflicts and duplicates, and the strongest team links.
- `out/graph.json`: node-link format (networkx/graphify style).

Ask "how does X connect to Y" (`cgraph path`) or "what relates to X" (`cgraph query`). Stdlib Python; graph libraries vendored (MIT).
