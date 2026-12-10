# Scheduling the cadence

| Job | When | Prompt |
|---|---|---|
| approvals + brief | weekdays 7:15 | "second brain: run approvals, then the morning brief" |
| collect | weekdays 18:00 | "second brain: collect" |
| ingest | Mon/Wed/Fri 18:30 | "second brain: ingest" |
| review | Fri 16:00 | "second brain: weekly review" |

Where to set it up:
- **Claude Cowork / Desktop**: scheduled tasks. They run with the user's connectors and local folders, so this is the best fit for M365 + OneDrive.
- **Claude Code**: `/loop` for a session, or the desktop app's scheduled tasks. Cloud scheduled tasks can't see a OneDrive folder on the user's PC.
- Everything is idempotent (dedupe by `--id`, an ingest manifest, log watermarks), so a missed or double run is harmless.
