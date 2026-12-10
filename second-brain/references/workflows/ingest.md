# ingest (every other day): compile raw/ into the wiki

1. `brain pending` lists the work. If there are more than 40 files, go through them in date order in batches. (In Claude Code you may hand batches to subagents, one per
   responsibility area, each returning proposed page edits; you apply them so a single writer owns the wiki.)
2. Read `wiki/index.md`, then for each raw file:
   - **Topic, project and people pages**: update `Current state`, add a dated `Timeline` line with the source link, and update a person's `last_contact`.
     Create missing pages with `brain new …`, and only for things likely to recur (a person who has shown up twice or more, a real project).
   - **Decisions**: any explicit decision gets a `brain new decision "<YYYY-MM-DD> <short title>"` page, linked from its topic or project.
   - **Commitments**: add Obsidian Tasks lines to ONE owning page (project › topic › person), never also on the meeting page. Write `- [ ] … 📅 date`
     when it's mine and `- [ ] … @[[Owner]] 📅 date` when someone owes me (`@FirstLast` with no link if they have no page). Use only stated due dates.
   - **Meetings** worth keeping (decisions, actions or strategy) get a page from `brain new meeting "YYYY-MM-DD <title>"`. Actions there are plain bullets that
     link the owning page. Routine meetings only add a line to the topic timeline.
   - **Contradictions**: strike through the old claim with the date and keep both sources. Never silently overwrite.
   - **Sensitivity**: keep `sensitivity:` tags on derived pages (add `sensitivity: mnpi` to their frontmatter).
3. Update `wiki/index.md` so every new page has a one-line entry under the right heading.
4. `brain mark-ingested <files…>`, then `brain lint`. Fix every broken link and unindexed page you caused.
5. `brain log ingest "<n> sources → <n> pages updated, <n> created, <n> decisions, <n> loops" --details "<one [[page]] per line>"`. The details are required, because review reads them.
6. Reply: what changed in 3-6 bullets, framed as "what's new in my world", plus any contradiction or risk worth the user's attention.
