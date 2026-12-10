# evening: capture, compile, review

1. Run `brain today`. Note `ingest due` and `review due`.
2. Collect per [collect](collect.md): one subagent per live source (mail, Teams, meetings, files), in parallel, on the smallest capable model.
   Each subagent runs `brain save` itself and returns counts plus blocked items.
3. If ingest is due (re-check `brain pending --brief`): follow [ingest](ingest.md).
4. For tomorrow's meetings with the boss, a key person or an open loop, write `outputs/briefs/<tomorrow> prep.md`: ≤5 lines each (goal, last touchpoint, open loops both ways, asks).
5. If review is due: follow [review](review.md).
6. `brain log evening "<n> captured, ingest <yes|no>, <n> prepped"`. Reply in ≤5 lines, flagging anything urgent captured.
