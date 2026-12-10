# Second Brain: an executive "work me" skill for Claude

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
| claude.ai / Cowork / Desktop | `cd second-brain && zip -r ../second-brain.zip . -x 'tests/*'`, then go to Settings → Capabilities → Skills → Upload |

Then connect **Microsoft 365** and **Zoom for Claude** in Settings → Connectors. A work tenant needs a one-time admin consent, and
drafting emails needs the admin to enable write actions. Finally, tell Claude "set up my second brain".

## Use

Say *"brief me"*, *"approvals"*, *"what did my boss ask?"*, *"collect"*, *"ingest"*, *"prep me for my 1:1 with Priya"*,
*"what did we decide on the MES vendor?"* or *"weekly review"*. For an automated daily rhythm, see
[`references/scheduling.md`](second-brain/references/scheduling.md).

## Layout

```
second-brain/
  SKILL.md                  router + rules that apply to every workflow
  references/connectors.md  capability-based connector detection + fallbacks
  references/workflows/     setup · collect · ingest · ask · approvals · boss · brief · review · graph
  references/scheduling.md
  templates/                vault CLAUDE.md (schema + profile) and page templates (Obsidian-compatible)
  scripts/brain.py          stdlib CLI: init · new · save · pending · mark-ingested · log · last · loops · people · context · lint · scan · vtt · status
  scripts/secondbrain/      vault · raw · wiki · loops · safety · vtt · cli
  tests/                    python3 -m unittest discover -s second-brain/tests
```

Design decisions are logged in [DECISIONS.md](DECISIONS.md).
