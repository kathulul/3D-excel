# review (weekly)

1. Run `brain lint` and fix every issue. `brain index` rebuilds the index.
2. Semantic pass over the pages touched this week (`grep -A40 "] ingest |" wiki/log.md | tail -80`): contradictions, stale `Current state`, claims without a source,
   concepts mentioned 3+ times with no page, and duplicate pages. Fix them, keeping the history.
3. Write `outputs/briefs/<YYYY-Www> review.md` (≤30 lines): decisions made; commitments closed and slipped (`brain loops`); boss asks status;
   cold relationships (`brain people --stale 21`); themes across topics; top 3 for next week.
4. Trim the CLAUDE.md hot cache: promote frequent people and terms, demote cold ones.
5. `brain log review "<week>: <n> fixes"`.
