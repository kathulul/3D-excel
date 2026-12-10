# evening: capture, compile, review

1. Run `brain today`. Note `ingest due` and `review due`.
2. Collect per [collect](collect.md): one subagent per live source (mail, Teams, meetings, files), in parallel, on the smallest capable model.
   Each subagent runs `brain save` itself and returns counts plus blocked items.
3. If ingest is due (re-check `brain pending --brief`): follow [ingest](ingest.md).
4. Write prep cards for tomorrow's meetings to `outputs/briefs/<tomorrow> prep.md`, per [meetings](meetings.md).
5. If review is due: follow [review](review.md).
6. `brain log evening "<n> captured, ingest <yes|no>, <n> prepped"`. Reply in ≤5 lines, flagging anything urgent captured.
