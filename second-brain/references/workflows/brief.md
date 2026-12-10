# brief (every morning): one screen to start the day

1. Run `brain status`, `brain loops --overdue` and `brain people --stale 30`.
2. **Today's calendar** (if it's live): for each meeting that matters, one line of context from the wiki (`brain context` on the attendees or project):
   last touchpoint, open loops, and what to push for. Skip routine meetings unless an open loop is attached to them.
3. Compose the brief at `outputs/briefs/YYYY-MM-DD.md`:
   - **Top 3 today**: the user's call, informed by deadlines, boss asks and overdue loops
   - **Meetings**, with prep lines
   - **Approvals waiting** (from today's approvals output if it exists, otherwise a quick count)
   - **Overdue**: mine | waiting on others (with a suggested nudge)
   - **Relationships going cold**: at most 3, with a reason to reconnect
   - **Housekeeping**: if `raw pending` is above 0 and the last ingest was 2+ days ago, suggest an ingest
4. `brain log brief "<date>"`. Reply with the brief itself, which fits on one phone screen.
