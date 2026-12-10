# morning: approvals + boss + brief

1. Run `brain today`. Its output feeds the brief.
2. **Run three jobs in parallel** if subagents are available (Claude Code, Cowork); otherwise run them in order. Give each a self-contained brief:
   vault path, boss name, responsibility areas, the time window, the workflow file to follow, and "return ≤15 lines, no prose".
   - A: [approvals](approvals.md). It returns the summary table.
   - B: [boss](boss.md). It returns ranked asks with draft locations.
   - C: calendar prep. For today's meetings that involve a key person, boss or open loop, it returns one line each: time, meeting, what to push for.
     It uses `brain context "<attendee or project>"`, and only for those meetings.
3. Compose the brief per [brief](brief.md) from `today` and A, B and C. Only the main agent writes files and logs.
4. `brain log morning "<n> approvals, <n> boss asks, <n> meetings prepped"`. Reply with the brief itself.
