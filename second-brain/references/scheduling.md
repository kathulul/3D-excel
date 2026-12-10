# Scheduling

There are two scheduled tasks. `brain today` decides what's due, so the schedule never needs tuning.

| Task | When | Prompt |
|---|---|---|
| Second brain: morning | weekdays 07:10 | "second brain: morning" |
| Second brain: evening | weekdays 18:10 | "second brain: evening" |

- The evening run ingests when ≥2 days have passed or 40+ items are waiting, and runs the review on Fridays.
- Create them with the scheduling tool your client has: Cowork or Desktop scheduled tasks (best: they see M365 connectors and the OneDrive vault),
  or the Claude Code desktop app's scheduled tasks. Cloud-hosted schedules can't reach a vault on the user's PC.
- If no scheduling tool is available, tell the user the two prompts above and the times. That's all they need.
- Runs are idempotent (source-id dedupe, ingest manifest, log watermarks), so missed or doubled runs are harmless.
