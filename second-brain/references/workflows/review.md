# review (weekly): lint the wiki and reflect

1. **Deterministic lint**: run `brain lint` and fix broken links, orphans (link them from a topic or the index, or merge them) and unindexed pages.
2. **Semantic lint**: skim pages updated this week (`grep -A40 "] ingest |" wiki/log.md | tail -80` lists them) for contradictions, stale "current state",
   claims without a source, concepts mentioned 3+ times that have no page, and duplicate people or projects. Fix them, keeping the history.
3. **Reflect**: write `outputs/briefs/YYYY-Www review.md`. Cover decisions made, commitments closed and slipped (`brain loops`), boss asks status,
   the stakeholder pulse (`brain people --stale 21`), themes across topics, and the top 3 for next week.
4. Trim the `CLAUDE.md` hot cache: promote people and terms that came up a lot, and demote the cold ones to their wiki pages.
5. `brain log lint "<n> fixes"` and `brain log review "<week>"`.
