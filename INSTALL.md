# Install Second Brain (10 minutes)

## You need
- Claude Team or Enterprise with Skills enabled. Cowork or Claude Desktop is best: it can reach a OneDrive folder and run scheduled tasks.
- The Microsoft 365, Zoom for Claude and Atlassian connectors. Your IT admin approves Microsoft 365 once for the company, and drafting emails needs their "write actions" switch.
- Python 3.10+ on your laptop (`python3 --version`). Corporate images usually have it already.

## Steps
1. Get `second-brain.zip` from the person who shared it. Don't unzip it.
2. Claude → Settings → Capabilities → Skills → Upload skill → choose the zip. Turn it on.
3. Settings → Connectors: connect Microsoft 365, Zoom for Claude and Atlassian (Jira + Confluence).
4. In a new chat, say: **set up my second brain**. Answer the one setup message (about 2 minutes).
5. Approve the two scheduled tasks it offers (morning 07:10, evening 18:10 on weekdays).
6. Say **help** any time to see what it does.

## What it will and won't do
- It reads your email, Teams, files, Zoom summaries, Jira and Confluence with your own access.
- Drafts only: it never sends, posts, approves or accepts anything.
- It blocks patient data and passwords, and tags MNPI and privileged material "do not share".
- Your vault is plain files in your OneDrive. Nobody else sees it unless you share the folder.
- It isn't a GxP system or a system of record.

## If something's wrong
Say **doctor**. It lists each problem and the fix.

## Updating
Upload the new zip under the same skill name. Your vault is untouched.
