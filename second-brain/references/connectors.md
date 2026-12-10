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

Report the result in one line, e.g. `Outlook ok, Teams ok, Jira ok, Zoom missing (fallback: paste)`. If a connector is missing or erroring,
read `connectors-fallbacks.md`.
