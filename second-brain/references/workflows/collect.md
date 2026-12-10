# collect (daily): capture what matters, raw

The goal: everything new since the last collect that touches a responsibility area lands in `raw/`. Capture, don't synthesise.

1. `brain status`, then `brain last collect`, to get the window: since that date, or the last 3 days on the first run.
2. Pull candidates from each live connector, newest first:
   - **Mail**: inbox and sent in the window. Skip newsletters, notifications, calendar noise and anything not matching a responsibility area, key person or project.
   - **Teams**: chats and channels where the user is mentioned, or which touch an area.
   - **Meetings**: Zoom AI summaries and action items, and Teams meeting recaps, for meetings in the window.
   - **Files**: SharePoint/OneDrive docs the user created, edited or was shared on in the window, if they're relevant.
3. **Filter** against `CLAUDE.md` responsibility areas. If unsure, include it but tag it `--meta relevance=low`. Aim for signal: 10-40 items a day, not 300.
4. **Capture** each one with `brain save --source <email|teams|zoom|teams-meeting|doc> --title "<subject>" --id "<source id>" --date <YYYY-MM-DD>
   --meta from="<sender>" --meta topics="<area>" --meta url="<deep link>"`, with the body on stdin.
   - The body is the substance: the thread text minus signatures, disclaimers and quoted history. Keep a meeting summary whole.
     A doc gets a ≤300-word summary plus its link, not the whole file.
   - Exit 2 means it was blocked (PHI or a credential). Skip it and list it in the reply. **Never** re-save it in a reworded form to dodge the block.
5. `brain log collect "<n> captured (<n> email, <n> teams, <n> meetings, <n> docs), <n> blocked"`.
6. Reply: the counts, anything blocked, and anything urgent spotted (but don't act on it).
