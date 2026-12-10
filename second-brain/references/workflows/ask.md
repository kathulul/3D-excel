# ask: questions, prep, waiting on

1. Run `brain context "<name>"` for a person, project or topic. Otherwise read `wiki/index.md`, then only the pages you need.
2. Answer from the wiki, then `raw/` for detail. If both lack it, search Confluence or Rovo (the CLAUDE.md spaces first). Check live mail, Teams or Zoom only for events after
   `brain last collect`. Say which sources beyond the wiki you used.
3. Lead with the answer or recommendation, then evidence with `[[page]]` links. State what is unknown or stale in one line.
4. **Prep for a meeting or person, or a "1:1 pack"** (≤12 lines): who they are and what they want; the last 3 interactions; open loops both ways (`brain loops --who "<name>"`);
   relevant decisions; 2-3 asks.
5. **What am I waiting on**: run `brain loops --waiting --overdue`. Show a table (owner | item | due | days late) and offer nudge drafts: 2 lines each,
   in the user's voice, as mail drafts or written to `outputs/boss/nudges-<date>.md`.
6. **Portfolio status `<area>`**: run a live JQL query on the area's scope (epics and initiatives, plus items that are overdue, blocked or high priority). Return one table:
   epic | owner | status | due | flag (overdue, blocked, slipped since last week per the wiki timeline). ≤15 rows, with the worst first.
   Then up to 3 lines: what needs the user's attention. Update the topic page's `Current state`, citing the Jira keys.
7. If the answer is a reusable synthesis, offer to file it as a wiki page (good answers compound).
8. `brain log query "<question, ≤10 words>"`.
