# ingest: compile raw/ into the wiki

1. Run `brain pending --brief` (metadata only). Skip `relevance=low` items that don't match an active project, and mark them ingested anyway.
2. **Large batch** (more than 25 items, and subagents are available): group the items by topic and give one subagent per group these inputs: its file list, the relevant
   wiki page paths, and the rules below. Each returns proposed edits as `page: change` lines. You apply them: there is one writer to the wiki.
3. **Rules for each item:**
   - Update the owning topic, project or person page: `Current state` (rewrite it, ≤6 bullets) plus one dated `Timeline` line with the source link `[[raw/…]]`.
     For people, also update `last_contact:` and `role:`.
   - New page (`brain new …`) only for things likely to recur: a person seen 2+ times, a real project, an explicit decision.
     Set `summary:` to one line of ≤12 words, because the index is built from it.
   - Decisions: `brain new decision "YYYY-MM-DD <title>"`, linked from the topic or project.
   - Commitments: one task line on ONE owning page. Mine: `- [ ] … 📅 date`. Owed to me: `- [ ] … @[[Owner]] 📅 date` (`@FirstLast` if they have no page).
     Use stated dates only. Meeting pages list actions as plain bullets.
   - Jira is the system of record for its own work: put the issue key and status on the project page (`ABC-123 In Progress, due Fri 12 Dec`), and never copy a Jira
     issue into a wiki task. Wiki tasks are only for commitments that live nowhere else (from email, chat or meetings).
   - Confluence: absorb decisions, owners and dates into the topic or project page with the page link. Don't mirror whole pages.
   - Contradictions: strike through the old claim with the date and keep both sources.
   - MNPI or privileged facts go on a separate `<Topic> (MNPI)` page with `sensitivity:` set, linked from the topic. Never mix them into a normal page.
   - A task someone asked of me records the requester as `(from [[Name]])`. `@Name` means they owe it.
4. Run `brain mark-ingested <files…>`, `brain index` and `brain lint`. Fix what you broke.
5. `brain log ingest "<n> sources, <n> pages updated, <n> created" --details "<one [[page]] per line>"`.
6. Reply with "What changed" in ≤5 bullets, plus any contradiction or risk.
