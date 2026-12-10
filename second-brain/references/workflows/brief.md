# brief: one phone screen

Inputs: `brain today` (run it if the morning workflow hasn't), plus the morning subagents' results. Write `outputs/briefs/<date>.md`.
If the evening run left `outputs/briefs/<date> prep.md`, link it from the Meetings line and don't copy it.

Format: lines, not sections. A label introduces a line only when 2+ items follow it. Omit empty lines. Each fact appears once. ≤20 lines.

```
# Fri 12 Dec
1. <top action>: <owner/deadline>
2. …
3. …
09:30 Vendor QBR: push for SLA credit. 14:00 1:1 Priya: CO-17 sign-off (prep: briefs/2026-12-12 prep.md)
Reply owed: Dev Patel, budget reforecast (4d); Ana Ruiz, CRO contract (3d)
Approvals 5: 4 drafted, 1 needs a look (Ariba PO $310K, no budget line). outputs/approvals/2026-12-12.md
Boss: board one-pager due Mon, draft ready. outputs/boss/…
Waiting: Bo Li, MES vendor shortlist, 6d late, nudge drafted
Ph3 readout in 36d [MNPI]
Cold: Sam Ortiz (14 Oct), shares the CDP budget
```

- Top 3 are your call: deadlines first, then boss asks, then overdue items.
- The brief is private to the user, so MNPI items can appear, marked `[MNPI]`, by title only.
- `brain log brief "<date>"`. Reply with the brief itself.
