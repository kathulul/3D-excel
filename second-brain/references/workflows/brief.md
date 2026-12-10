# brief: one phone screen

Inputs: `brain today` (run it if the morning workflow hasn't), plus approvals, boss and calendar results if available.
Write `outputs/briefs/<date>.md`, prepending any prep the evening run left there. The format, in this order (omit any empty section):

```
# Fri 12 Dec
Top 3
1. <action, owner/deadline>
Meetings
09:30 <meeting>: <what to push for>
Approvals (<n>): <n> routine drafted, <n> need a look → outputs/approvals/<date>.md
Boss asks (<n>): <ask> due <date>, <status>
Overdue: mine <item> (<date>) · waiting <owner>: <item> (<n>d late, nudge drafted?)
Going cold: <name> (<last contact>): <reason to reconnect>
Housekeeping: <only if ingest or review is due>
```

The top 3 are your call: deadlines, then boss asks, then overdue items. ≤25 lines in total.
`brain log brief "<date>"`. Reply with the brief itself.
