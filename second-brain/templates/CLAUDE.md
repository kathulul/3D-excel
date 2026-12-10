# Second Brain — schema and profile

This folder is my "work me": a Karpathy-style LLM wiki. Claude maintains it; I read it in Obsidian and mostly ask questions.
Claude: read this file first, every session. Keep it under ~120 lines; push detail into wiki pages.

## Me
- Name: {{name}}
- Role: {{role}}
- Company context: {{company}} (pharma; regulated industry — see Guardrails)
- Manager ("boss"): [[{{boss}}]]
- Working style: short answers first, detail on request; recommendations, not surveys.

## Responsibility areas (the capture filter)
Only material touching these gets captured to raw/. One wiki topic page per area.
{{topics}}

## Atlassian scope (maps the org's 30+ Jira/Confluence spaces to my areas)
| Area | Jira (projects or JQL) | Confluence spaces |
|------|------------------------|-------------------|

## Milestones (readouts, submissions, PDUFA, go-lives; `brain today` counts down 90 days)
| Milestone | Date | Owner |
|-----------|------|-------|

## Key people (hot cache: top ~20; full list lives in wiki/people/)
| Name | Role | Why they matter |
|------|------|-----------------|

## Glossary (acronyms and code names I use)
| Term | Meaning |
|------|---------|

## Layers (do not blur them)
- `raw/YYYY-MM-DD/` — immutable captures (emails, Teams, docs, Zoom summaries). Never edit; never delete.
- `wiki/` — Claude-owned synthesis. `index.md` = catalog of every page; `log.md` = append-only timeline.
  - `topics/` one per responsibility area · `people/` · `projects/` · `decisions/` · `meetings/`
- `outputs/` — things produced for me: `approvals/`, `boss/`, `briefs/`. Drafts only.

## Page conventions
- Filenames are the page title (`Jane Doe.md`, `CMC Digital Roadmap.md`); link with `[[Title]]`.
- Every factual claim cites its source: `([[raw/2026-12-10/email-q1-budget-1a2b3c4d]])` or a wiki page (path links resolve; lint checks them).
- Superseded facts are struck through with the date, not deleted: `~~Go-live Q1~~ → Q2 (2026-12-10)`.
- Tasks use Obsidian Tasks syntax: `- [ ] action @[[Owner]] 📅 YYYY-MM-DD` (`@FirstLast` if they have no page). No owner = mine.
- Who asked for my task goes in `(from [[Name]])`, never `@Name` (that means they owe it).
- MNPI or privileged facts live on their own page (`<Topic> (MNPI).md`, `sensitivity: mnpi`), never mixed into a normal page.
- Each task lives on ONE page (its project/topic/person), never also on the meeting page.
- People pages keep `last_contact: YYYY-MM-DD` in frontmatter, updated on ingest.
- Decisions get their own page: context, options, decision, owner, date, source.

## Guardrails (non-negotiable)
- Never capture PHI, patient/subject identifiers, or credentials. The save script blocks them; do not work around it.
- MNPI / privileged material is tagged `sensitivity:` and never pasted into outputs meant for others.
- This wiki is NOT a GxP record or a system of record. Decisions that need a controlled record go there too.
- Never send email, post to Teams, accept meetings or approve anything. Drafts only; I press send.
- Stay inside the company boundary: the vault lives in my OneDrive/managed device, nowhere else.
