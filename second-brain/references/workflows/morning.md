# morning: the day, ready to act on

1. Run `brain today`. The window is since the last `morning` run, or 3 business days. If it says `catch-up`, the user was away: see [brief](brief.md).
2. Run four jobs in parallel if subagents are available, otherwise in order. Each gets: vault path, boss, areas, window, the CLAUDE.md Preferences,
   its instructions, and "return ≤15 lines, no prose".
   - A, approvals: follow [approvals](approvals.md).
   - B, boss asks: follow [boss](boss.md).
   - C, meetings: follow [meetings](meetings.md). Prep cards for today (reuse `outputs/briefs/<date> prep.md` if the evening wrote it), recap drafts for yesterday.
   - D, owed: replies the user owes (the last message in a mail or Teams thread asks them something, unanswered 2+ business days; no approvals),
     and nudges they're owed (`brain loops --waiting --overdue`: draft a ≤3-line nudge for each). ≤10 lines: person, topic, days, drafted or not.
3. Write the brief per [brief](brief.md). Only you write files and logs.
4. `brain log morning "<n> approvals, <n> boss asks, <n> recaps, <n> owed"`. Reply with the brief.
