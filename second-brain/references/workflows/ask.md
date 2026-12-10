# ask: questions, prep, waiting on

1. Run `brain context "<name>"` for a person, project or topic. Otherwise read `wiki/index.md`, then only the pages you need.
2. Answer from the wiki. Go to `raw/` only for detail it lacks. Use connectors only for things newer than `brain last collect`, and say so.
3. Lead with the answer or recommendation, then evidence with `[[page]]` links. State what is unknown or stale in one line.
4. **Prep for a meeting or person** (≤12 lines): who they are and what they want; the last 3 interactions; open loops both ways (`brain loops --who "<name>"`);
   relevant decisions; 2-3 asks.
5. **What am I waiting on**: run `brain loops --waiting --overdue`. Show a table (owner | item | due | days late) and offer nudge drafts: 2 lines each,
   in the user's voice, as mail drafts or written to `outputs/boss/nudges-<date>.md`.
6. If the answer is a reusable synthesis, offer to file it as a wiki page (good answers compound).
7. `brain log query "<question, ≤10 words>"`.
