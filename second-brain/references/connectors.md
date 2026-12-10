# Connectors

Detect by capability, not by name: names differ across claude.ai, Cowork and Claude Code (`mcp__<server>__<tool>`, possibly deferred: search for
`outlook`, `mail`, `calendar`, `teams`, `sharepoint`, `zoom`). Report one line, e.g. `Outlook ok, Teams ok, Zoom missing (fallback: paste)`.

| Capability | Typical tools | If missing |
|---|---|---|
| Mail search/read | `outlook_email_search`, `read_resource` | User pastes, or gives a file: `brain save --source email --title "<subject>" --file <path>` |
| Mail draft | `*draft*` (admin must enable write actions) | Write drafts to `outputs/` as To / Subject / Body |
| Calendar | `outlook_calendar_search` | Ask for today's meetings in one line, or skip that part and say so |
| Teams chat | `chat_message_search` | User pastes the thread |
| Files | `sharepoint_search`, `sharepoint_folder_search` | User names the doc; capture a summary, not the file |
| Meetings | Zoom for Claude tools; Teams recaps via M365 | Paste the summary, or `brain save --source zoom --title "<meeting>" --vtt --file x.vtt` |

Gotchas: work tenants need one-time Entra admin consent. Zoom returns summaries without transcripts when a meeting wasn't cloud-recorded: the summary is enough.
Personal Microsoft accounts have no Teams or SharePoint. Always pass the source id as `--id` so re-runs never duplicate.
