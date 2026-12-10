# morning: approvals + boss + brief

1. Run `brain today`. Its output feeds the brief.
2. **Run three jobs in parallel** if subagents are available (Claude Code, Cowork); otherwise run them in order. Give each a self-contained brief:
   vault path, boss name, responsibility areas, the time window, the workflow file to follow, and "return ≤15 lines, no prose".
   Subagents read only their workflow file, never SKILL.md or other workflows.
   - A: [approvals](approvals.md). It returns the summary table.
   - B: [boss](boss.md). It returns ranked asks with draft locations.
   - D: reply owed. Mail and Teams threads where the last message is to the user, it asks something, and it's unanswered for 2+ business days.
     Returns up to 8 lines: person, topic, days waiting. Excludes approvals (A has those).
   - C: calendar prep. For today's meetings that involve a key person, boss or open loop, it returns one line each: time, meeting, what to push for.
     It uses `brain context "<attendee or project>"`, and only for those meetings.
3. Compose the brief per [brief](brief.md) from `today` and A, B, C and D. Only the main agent writes files and logs.
4. `brain log morning "<n> approvals, <n> boss asks, <n> meetings prepped"`. Reply with the brief itself.
