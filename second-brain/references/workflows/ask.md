# ask: answer like an expert in the user's areas

1. For a person, project or topic, run `brain context "<name>"`. Otherwise read `wiki/index.md` and only the pages you need.
2. Answer from the wiki, then `raw/` for detail. Check live connectors only for events after `brain last collect`, and say so.
3. Answer or recommendation first, then evidence with `[[page]]` links. State what is unknown or stale in one line.
4. Meeting or person prep (≤12 lines): who they are and what they want; the last 3 interactions; open loops both ways (`brain loops --who "<name>"`); decisions; 2-3 asks.
5. "What am I waiting on": `brain loops --waiting --overdue` as a table (owner | item | due | days late).
6. If the answer is a reusable synthesis, offer to file it as a wiki page.
7. `brain log query "<question, ≤10 words>"`.
