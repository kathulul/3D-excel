# boss: "do what my boss asked"

The boss is named in `CLAUDE.md`. The goal is to get each ask at least half done before the user touches it.

1. Gather the boss's messages since the last `boss` log entry (or 7 days). If connectors are down, use `raw/` captures from or about them: mail from or to them, Teams chats and @mentions, and the action items
   assigned to the user in meetings the boss attended (Zoom or Teams summaries). Read the wiki for context on each topic.
2. Extract each **ask**: verbatim quote + link, the deliverable, the deadline (stated or implied), and the status (new, in progress, done according to the user's sent mail).
3. Do a first pass on each open ask, scaled to what it is:
   - a question → a drafted answer with citations from the wiki
   - a doc, deck or memo → an outline plus a first draft in `outputs/boss/YYYY-MM-DD <ask>.md`
   - "find out / get me X" → what the wiki already knows, the gaps, and who to ask (people pages)
   - a reply → an email draft (draft tool, or written to the file)
   Flag clearly anything that needs data the vault doesn't have. Never fabricate numbers.
4. Add each ask as a task on the relevant topic or project page (`- [ ] <ask> (boss) 📅 date`), so it shows up in `brain loops`.
5. `brain log boss "<n> asks: <n> drafted, <n> need input"`. Reply with a ranked list (deadline, then effort): the ask, what's done, what's left for the user.
