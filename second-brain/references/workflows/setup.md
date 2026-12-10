# setup (5 minutes; also "doctor")

"doctor": run `brain doctor`, show the FIX lines with how to fix each, then stop.

1. **Ask once, in one message**, offering defaults the user can accept:
   - Vault location. Default: `<OneDrive for Business>/SecondBrain` (stays in the tenant, backed up). Fall back to `~/SecondBrain`.
   - Name, role, company, boss.
   - 3-7 responsibility areas. These are the capture filter.
   - Anything never to capture (people, projects, keywords).
2. **One call**: `brain --vault "<path>" init --name "…" --role "…" --company "…" --boss "…" --topics "A; B; C"`.
   Tell the user to set `SECOND_BRAIN_DIR=<path>` permanently, or note the path in their Claude project instructions.
3. **Bootstrap** (only if connectors are live): scan 14 days of sent mail, calendar and Teams. Propose the top 15 people (by interaction count, with role) and
   up to 10 projects as one table. The user strikes items out. Create the kept ones with `brain new person|project "…"`, put a one-line `summary:`/`role:` in each,
   and fill CLAUDE.md's Key people table. Capture nothing yet.
4. **Atlassian scope** (if it's live): find the Jira projects where the user's issues were assigned, reported, watched or mentioned in the last 90 days, and the
   Confluence spaces they edited or were mentioned in. Propose a mapping to the responsibility areas as one table. Write the kept rows into CLAUDE.md's Atlassian scope.
   This mapping is what keeps capture focused across 30+ teams.
5. **Schedule**: offer the 2 scheduled tasks in `../scheduling.md` and create them with the user's OK.
6. Run `brain index` and `brain doctor`. Reply in at most 5 lines: vault path, topics, people, schedule, "say help any time".
