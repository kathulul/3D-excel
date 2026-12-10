# collect: capture what matters, raw

1. The window is from `brain last collect` (or 3 days on the first run) until now.
2. Pull candidates from each live connector, newest first:
   - Mail: inbox and sent. Teams: chats and channels with mentions or responsibility-area matches.
   - Meetings: Zoom AI summaries and action items, Teams recaps. Files: SharePoint/OneDrive docs created, edited or shared with the user.
   - Jira: `(assignee = currentUser() OR reporter = currentUser() OR watcher = currentUser()) AND updated >= "<window start>"`, plus
     epics and initiatives in the scope projects with status, due date or priority changes. Request only `summary,status,assignee,duedate,priority,updated,parent`, ≤50 results.
   - Confluence: pages in scope spaces created or updated in the window, and pages mentioning the user. Triage on title and excerpt.
3. **Triage on metadata first** (sender, subject, participants, title) against CLAUDE.md areas, key people and "never capture". Open a body only if it passes.
   Skip newsletters, notifications, auto-replies and calendar noise. Aim for 10-40 items a day.
4. Capture each one: `brain save --source <email|teams|zoom|teams-meeting|doc|jira|confluence> --title "<subject>" --id "<source id>" --date <YYYY-MM-DD>
   --meta from="<sender>" --meta topics="<area>" --meta url="<link>"`, with the body on stdin.
   - Jira: one capture per issue change, with `--id "<KEY>@<updated>"` so each change is captured once. The body is key, summary, status, assignee, due date,
     and a one-line summary of what changed (or the latest comment).
   - Confluence: `--id "<page id>@<version>"`. The body is a ≤200-word summary, the decisions or owners stated, and the link.
   - The body is the substance only: strip signatures, disclaimers and quoted history. Keep meeting summaries whole. A doc gets a ≤300-word summary plus its link.
   - Uncertain relevance: add `--meta relevance=low`.
   - Exit 2 means blocked: skip it and list it. Never reword content to get past the block.
5. `brain log collect "<n> captured: <n> email, <n> teams, <n> meetings, <n> docs, <n> jira, <n> confluence; <n> blocked"`.
