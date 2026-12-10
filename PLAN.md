# Plan (user direction, 10 Dec): one thing, done really well

- [x] 1 Remove all Atlassian (Jira, Confluence, Rovo, JQL) from second-brain, INSTALL, README, DECISIONS (mark superseded)
- [x] 2 Streamline second-brain to 4 user-facing commands: set up, morning, evening, ask. Cut: graph workflow, milestones, 1:1 pack, delegation, pre-read digests, nudge drafts, portfolio
- [x] 3 New skill `confluence-graph/` (quarantined; separate zip):
      crawl spaces via connector -> `raw/` page snapshots (PHI-scanned) -> subagents extract NL relations (JSONL, evidence quote)
      -> `cgraph build`: pages, spaces/teams, people, entities; structural + NL edges; communities; time
      -> graph.json (graphify node-link compatible) + one HTML (2D/3D toggle, time axis, as-of slider, teams view, search, evidence panel) + short report
      -> `cgraph query/path` for questions. Stdlib only, incremental by page version, tests
- [x] 4 Independent audit agent on both skills (usefulness, tokens, safety, code); fix findings
- [x] 5 Tests green, both zips built, commit, push, terse report
