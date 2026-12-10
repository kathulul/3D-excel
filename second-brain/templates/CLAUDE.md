# Second Brain — schema and profile

This folder is my "work me": a Karpathy-style LLM wiki. Claude maintains it; I read it in Obsidian and mostly ask questions.
Claude: read this file first, every session. Keep it under ~120 lines; push detail into wiki pages.

## Me
- Name: {{name}}
- Role: {{role}}
- Company context: {{company}} (pharma; regulated industry)
- Manager ("boss"): [[{{boss}}]]
- Working style: short answers first, detail on request; recommendations, not surveys.

## Responsibility areas (the capture filter)
Only material touching these gets captured to raw/. One wiki topic page per area.
{{topics}}

## Key people (hot cache: top ~20; full list lives in wiki/people/)
| Name | Role | Why they matter |
|------|------|-----------------|

## Preferences (the user's corrections; apply every run)

## Glossary (acronyms and code names I use)
| Term | Meaning |
|------|---------|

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

