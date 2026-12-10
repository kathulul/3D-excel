---
name: second-brain
description: >
  Executive "work me": a Karpathy-style LLM wiki built from my Outlook email, Teams chats, SharePoint/OneDrive
  docs and Zoom AI meeting summaries, plus daily approval drafting and "do what my boss asked". Use when the
  user says second brain, work me, wiki, collect, ingest, brief me, morning brief, approvals, what did my boss
  ask, prep me for, what do we know about, who is, what did we decide, open loops, waiting on, weekly review,
  or asks a question about their own projects, people, decisions or responsibility areas.
---

# Second Brain

A personal knowledge base that Claude maintains and the user queries. It follows Karpathy's LLM-wiki layers:
`raw/` holds immutable captures, `wiki/` holds the synthesis Claude keeps up to date, and `CLAUDE.md` is the schema.
The vault is plain markdown, so the user can open it in Obsidian.

`brain` below means `python3 <this skill dir>/scripts/brain.py`. It needs only the standard library and Python 3.10+.
It does the deterministic work: capturing, deduplicating, the safety scan, open loops, recency, linting and the log.
Claude does everything that needs judgment.

## Every run

1. **Find the vault.** Use `$SECOND_BRAIN_DIR`, else `~/SecondBrain`. If `brain status` says there is no vault, run the **setup** workflow.
2. **Read `<vault>/CLAUDE.md`.** It holds the user's role, boss, responsibility areas, key people, glossary and rules.
3. **Detect connectors** once per session (see [references/connectors.md](references/connectors.md)), then say in one line what is
   live, for example "Outlook ✓ Teams ✓ SharePoint ✓ Zoom ✗ (paste or export summaries)". Never fail for lack of a connector:
   each workflow has a fallback.
4. **Route** the request to one workflow and read only that file:

| User says | Workflow | Cadence |
|---|---|---|
| set up, first run, no vault | [setup](references/workflows/setup.md) | once |
| collect, capture, save today's stuff | [collect](references/workflows/collect.md) | daily |
| ingest, update the wiki, compile | [ingest](references/workflows/ingest.md) | every other day |
| any question about their work, prep me for X, who is X | [ask](references/workflows/ask.md) | on demand |
| approvals, what do I need to sign off | [approvals](references/workflows/approvals.md) | every morning |
| what did my boss ask, do what the boss asked | [boss](references/workflows/boss.md) | daily or on demand |
| brief me, morning brief, what's today | [brief](references/workflows/brief.md) | every morning |
| weekly review, lint, health check, clean up | [review](references/workflows/review.md) | weekly |
| show the graph, map relationships | [graph](references/workflows/graph.md) | on demand |

To automate the cadence, see [references/scheduling.md](references/scheduling.md).

## Rules that apply to every workflow

- **Read-only toward the world.** Never send, post, accept, decline, approve or delete anything in Outlook, Teams or Zoom.
  The only write allowed is creating email drafts the user sends themselves. Anything else goes to `outputs/` as text.
- **Every capture goes through `brain save`.** It runs the PHI and credential block and the MNPI and privilege flag. Never
  write to `raw/` directly, and never work around a block. Exit code 2 means the capture was not saved: tell the user why.
- **`raw/` is immutable.** Fix mistakes in the wiki and keep the history (strike through the old fact, don't delete it).
- **Cite or don't claim.** Wiki facts and answers link their source page. Mark uncertainty as such and never invent facts.
- **Material tagged MNPI or privileged** never leaves the vault: keep it out of drafts, outputs for others, and any external tool.
  `brain` marks such lines `[MNPI: do not share]`. Treat that marker as a hard stop for anything that goes out.
- **Use only the user's own access.** Connectors run as the user. Don't widen scope, and don't touch shared mailboxes unless the user asks.
- **Keep chat short.** The work product goes in the vault or `outputs/`. Reply with what changed, what needs the user, and the file links.
- **Log it.** Every workflow ends with `brain log <op> "<one-line summary>"`.
