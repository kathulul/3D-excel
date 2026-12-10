# Connector detection and fallbacks

Connectors are tools in your own tool list, not something the scripts can call. Detect them by **capability**,
not by exact name, because names differ between claude.ai, Cowork, Claude Desktop and Claude Code (where they appear as
`mcp__<server>__<tool>` and may be deferred: search your tool registry for `outlook`, `mail`, `calendar`, `teams`,
`sharepoint`, `onedrive`, `zoom`, `meeting`).

| Capability | Look for tools that… | Typical names (they vary) | Needed by |
|---|---|---|---|
| Mail search/read | search or read Outlook messages | `outlook_email_search`, `read_resource` | collect, approvals, boss, brief |
| Mail draft | create a draft (needs the admin to enable write actions) | `*create_draft*`, `*draft*` | approvals, boss |
| Calendar | list or search Outlook/Teams events | `outlook_calendar_search` | brief, ask (prep), collect |
| Teams chat | search Teams chats and channels | `chat_message_search` | collect, boss |
| Files | search SharePoint/OneDrive | `sharepoint_search`, `sharepoint_folder_search` | collect, ask |
| Teams meetings | read meeting summaries or transcripts | under the M365 connector (Calendar) | collect |
| Zoom meetings | search meetings, AI summaries, transcripts, action items | Zoom for Claude connector tools | collect, brief |
| Jira | search issues by JQL, read an issue | v1: `searchJiraIssuesUsingJql`, `getJiraIssue`; v2: `discover` then `executeRead` | collect, ask (roll-up), approvals |
| Confluence | search pages by CQL, read a page | v1: `searchConfluenceUsingCql`, `getConfluencePage`; v2: via `discover`/`executeRead` | collect, ask |
| Rovo search | one search across Jira, Confluence and connected apps | `search`, Teamwork Graph tools | ask, setup |

Report the result in one line, then go on. Ask the user to connect something only when the current workflow
can't do its core job without it, and say so once per session.

## Fallbacks (never fail outright)

| Missing | Do this instead |
|---|---|
| Mail or Teams | The user pastes the thread or gives a file path. Capture it with `brain save --source email --file <path>` (or the body on stdin). |
| Mail draft (write disabled) | Write each draft to `outputs/approvals/` or `outputs/boss/` as `To / Subject / Body`, ready to paste. |
| Zoom | Zoom web → Recordings / Summaries → export or copy the AI summary. For a `.vtt` transcript: `brain save --source zoom --vtt --file x.vtt`. |
| Calendar | Ask for today's meeting list in one line, or skip the calendar part of the brief and say so. |
| Files | The user names the doc, and you capture an excerpt or summary, not the whole file. |
| Atlassian | The user pastes the issue or page, or exports a Jira filter as CSV. Capture each row with `brain save --source jira`. |

## Known gotchas
- The Microsoft 365 connector needs a one-time Entra admin consent on work tenants. Write actions (drafts) are a separate admin toggle.
- The Zoom connector can return a summary without a transcript when a meeting wasn't cloud-recorded. The summary is enough: capture it.
- Personal Microsoft accounts get no Teams or SharePoint tools.
- Atlassian is read-only for this skill: never call `executeWrite` or `executeDestructive`, create issues, or comment.
- Jira at scale: always request only the fields you need (`summary,status,assignee,duedate,priority,updated,parent`) and cap results (≤50 per query).
  Never pull full Confluence bodies during triage; use the search excerpt, and open a page only if it passes.
- Keep source ids (message id, meeting UUID, file id) and pass them as `--id` so a re-run never duplicates a capture.
