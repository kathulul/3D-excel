# evening: capture, compile, prep tomorrow

1. Run `brain today`. Note `ingest due` and `review due`.
2. Run [collect](collect.md), with one subagent per live source (mail, Teams, meetings, files, Jira, Confluence) in parallel, on the smallest capable model.
   Each subagent calls `brain save` itself (saves are idempotent and per-file) and returns counts plus blocked items.
3. If ingest is due (re-check with `brain pending --brief`; collect may have added items): run [ingest](ingest.md).
4. **Prep tomorrow**: for tomorrow's meetings that involve the boss, a key person, a decision or an open loop, append a prep section to
   `outputs/briefs/<tomorrow> prep.md`. Per meeting, ≤5 lines: goal, last touchpoint, open loops both ways, 1-2 asks.
   If a deck or doc is attached to the invite, add a ≤5-bullet pre-read: the decision asked of the user, the numbers, and the risks.
5. If review is due: run [review](review.md).
6. `brain log evening "<captured n>, ingest <yes/no>, <n> meetings prepped"`. Reply in ≤6 lines. Mention anything urgent captured (but don't act on it).
