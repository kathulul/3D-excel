# setup (once, about 10 minutes)

1. Ask where the vault should live. Recommend a folder inside the user's **OneDrive for Business** sync folder: it stays inside the
   company boundary, gets backed up and syncs across devices. Then `export SECOND_BRAIN_DIR=<path>` (or pass `--vault`) and run `brain init`.
2. Interview the user in **one message** with at most 6 questions, offering defaults they can accept:
   role and remit; boss's name; 3-7 responsibility areas (the capture filter); top 10-20 people; acronyms and code names; anything never to capture.
3. **Bootstrap from connectors**, if they're live (see `../connectors.md`). Skim the last 14 days of sent mail, calendar and Teams to propose
   people (by frequency), projects and topic names. Show the proposals and let the user strike items out. Don't capture anything yet.
4. Fill in `CLAUDE.md` (replace every `{{…}}`). Create pages with `brain new topic|person|project "<Title>"` and list each in `wiki/index.md`.
5. Offer to schedule collect, approvals, brief and ingest (`../scheduling.md`), and suggest opening the vault in Obsidian.
6. `brain log setup "<n> topics, <n> people, <n> projects"`.
