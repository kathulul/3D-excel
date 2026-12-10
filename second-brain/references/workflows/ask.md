# ask: answer like an expert in my areas

1. Read `wiki/index.md` and pick the relevant pages. For a person, project or topic, also run `brain context "<Name>"`.
2. Answer from the wiki first. Go to `raw/` only for detail the wiki lacks. Use live connectors only for things newer than the last collect
   (check `brain last collect`), and say when you've done so.
3. Lead with the answer (a recommendation if they asked for one), then the evidence with `[[page]]` citations. Say plainly what is unknown or stale.
4. **Prep for a meeting or person**: who they are and what they care about, our last 3 interactions, open loops both ways
   (`brain loops --who "<Name>"`), relevant decisions, and 2-3 suggested asks or talking points. Keep it to one screen.
5. If the answer is a reusable synthesis (a comparison, a status roll-up, a "why did we decide X"), offer to file it as a wiki page. Karpathy's point is that
   good answers compound. If they accept: create it and index it.
6. `brain log query "<question, ≤10 words>"`, always: it's the user's trail of what they asked.
