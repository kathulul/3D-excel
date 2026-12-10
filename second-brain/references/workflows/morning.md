# morning: the day, ready to act on

1. Run `brain today`.
2. Run four jobs in parallel if subagents are available, otherwise in order. Each gets: vault path, boss, areas, window (since the last `morning` log entry, or 3 business days),
   its instructions, and "return ≤15 lines, no prose".
   - A, approvals: follow [approvals](approvals.md).
   - B, boss asks: follow [boss](boss.md).
   - C, meetings: today's meetings involving the boss, a key person or an open loop. One line each: time, meeting, what to push for (from `brain context`).
   - D, replies owed: mail and Teams threads where the last message asks the user something, unanswered 2+ business days. ≤8 lines: person, topic, days. No approvals.
3. Write the brief per [brief](brief.md). Only you write files and logs.
4. `brain log morning "<n> approvals, <n> boss asks, <n> replies owed"`. Reply with the brief.
