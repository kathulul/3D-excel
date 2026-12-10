# Connector fallbacks and gotchas

## Fallbacks (never fail outright)

| Missing | Do this instead |
|---|---|
| Mail or Teams | The user pastes the thread or gives a file path. Capture it with `brain save --source email --file <path>` (or the body on stdin). |
| Mail draft (write disabled) | Write each draft to `outputs/approvals/` or `outputs/boss/` as `To / Subject / Body`, ready to paste. |
| Zoom | Zoom web → Recordings / Summaries → export or copy the AI summary. For a `.vtt` transcript: `brain save --source zoom --vtt --file x.vtt`. |
| Calendar | Ask for today's meeting list in one line, or skip the calendar part of the brief and say so. |
| Files | The user names the doc, and you capture an excerpt or summary, not the whole file. |

## Known gotchas
- The Microsoft 365 connector needs a one-time Entra admin consent on work tenants. Write actions (drafts) are a separate admin toggle.
- The Zoom connector can return a summary without a transcript when a meeting wasn't cloud-recorded. The summary is enough: capture it.
- Personal Microsoft accounts get no Teams or SharePoint tools.
- Keep source ids (message id, meeting UUID, file id) and pass them as `--id` so a re-run never duplicates a capture.
