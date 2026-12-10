# setup (and "doctor")

"doctor": run `brain doctor` and show each FIX line with its fix. Stop.

1. Ask once, in one message, with defaults: vault location (default `<OneDrive for Business>/SecondBrain`); name, role, company, boss;
   3-7 responsibility areas (the capture filter); anything never to capture.
2. `brain --vault "<path>" init --name "…" --role "…" --company "…" --boss "…" --topics "A; B; C"`. This saves the vault path for scheduled runs.
3. If connectors are live: scan 14 days of sent mail, calendar and Teams, then propose the top 15 people (with role) and up to 10 projects in one table.
   The user strikes items out. Create the kept ones with `brain new person|project "…"`, give each a one-line `role:` or `summary:`, and fill CLAUDE.md's Key people.
4. Create the two scheduled tasks in `../scheduling.md` with the user's OK.
5. `brain index`, then `brain doctor`. Reply in ≤4 lines: vault, topics, people, schedule.
