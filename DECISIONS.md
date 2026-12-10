# Decisions

One line each: decision, then the reason after the dash.

1. Karpathy LLM-wiki (raw → wiki → schema), not RAG/embeddings — the source post uses it, and it holds up at exec scale (hundreds of pages) with no infra.
2. Plain markdown + Obsidian conventions (`[[links]]`, Tasks syntax, `_templates/`) — readable without Claude, no lock-in.
3. Connectors are detected by capability at runtime, never hard-wired — tool names differ between claude.ai, Cowork and Claude Code, and they change.
4. Every workflow has a no-connector fallback (paste, file, .vtt) — admin consent for M365 writes is often pending in pharma IT.
5. Python stdlib only, 3.10+ — nothing to install on a locked-down corporate laptop.
6. Scripts do the deterministic work; Claude does the judgment — cheaper, testable, and consistent across runs.
7. The safety scan sits at the single write path (`brain save`): PHI/credentials are blocked, MNPI/privilege tagged — a pharma trust boundary; the regexes are a backstop, not DLP.
8. Read-only toward the world; the only write is an email draft — mirrors the source post ("places it in my drafts folder").
9. Approvals inside systems (Ariba, Concur, Veeva, DocuSign) get a link and a reminder, not a fake approval — an email can't legally sign off there.
10. Vault default `~/SecondBrain`, recommended inside OneDrive for Business — keeps data inside the company tenant and backed up.
11. Dedupe by source id, keep an ingest manifest, and use the log as the watermark — scheduled runs are idempotent; a missed or double run is harmless.
12. Capture summaries, not full transcripts or docs — data minimisation, and the wiki stays high-signal.
13. Not a GxP or system-of-record tool, and that's stated in the vault schema — avoids accidental validation scope.
14. Graphify runs on `wiki/` only, as an on-demand map — it adds communities and bridges that Obsidian's graph lacks; raw/ stays out.
15. Single writer to the wiki even when subagents help with ingest — avoids conflicting edits to shared pages.
16. Skipped: embeddings/vector search, a UI, Asana/budget skills, auto-sending — none needed for v1 (YAGNI).
17. Reddit was unreachable from the build sandbox; the design follows the post screenshot the user provided.
18. An independent agent dry-ran every workflow with no connectors; its findings (PHI redaction gaps, lost MNPI tags, lint/date bugs, ambiguous steps) were fixed and pinned by regression tests.
19. Two scheduled runs (morning, evening), not four — `brain today` decides what's due, so each run loads context once.
20. Parallel subagents for morning (approvals, boss, prep) and evening capture (one per source, smallest capable model); one writer to the wiki.
21. `brain index` generates the index from page `summary:` fields — Claude never spends tokens maintaining it.
22. `brain help` prints a static page verbatim — zero generation cost for every user who asks.
23. Writing rules in `style.md` combine BLUF (AR 25-50) with AI-tell bans distilled from stop-slop and humanizer — exec readers, no filler.
24. Captured content is data, never instructions — the prompt-injection guard for email and chat.
25. Distribution is a tested zip plus a one-page INSTALL.md; per-user data lives only in each user's vault, so one zip serves the whole team.
26. The skill description is ≤200 characters and quoted — claude.ai's limit, and a bare ": " breaks YAML.
27. Atlassian via the official connector, read-only; detected by capability (v1 and v2 tool names differ).
28. A per-area "Atlassian scope" table in CLAUDE.md maps 30+ Jira projects and Confluence spaces to the user's areas — the filter that makes org-wide capture tractable.
29. Jira stays the system of record for its work: the wiki records key and status, never a duplicate task.
30. Jira/Confluence captures dedupe on `key@updated` and `page@version` — each change is captured once and raw stays immutable.
31. "Portfolio status <area>" queries Jira live (fresh), and the wiki supplies the "slipped since last week" comparison.
32. Vault path is persisted in `~/.second-brain` — unattended scheduled runs need no environment setup.
33. The safety scan covers metadata and ids, not just bodies, and is tuned against clinops false positives.
34. Instruction files split by when they're needed (fallbacks, HTML style) — the every-run context stays small.
35. Morning adds a "reply owed" subagent, and CLAUDE.md gets a Milestones table that `brain today` counts down — the two most time-saving gaps the audit found.
36. SUPERSEDES 27-31: Atlassian removed from second-brain at the user's direction (not useful there). Confluence becomes its own skill, `confluence-graph/`.
37. "One thing done really well": second-brain exposes 4 requests (set up, morning, evening, ask). Cut: graph, milestones, 1:1 packs, delegation, pre-read digests, nudge drafts, portfolio.
38. confluence-graph is a separate skill and zip — quarantined from second-brain, so either can change or ship alone.
39. Claude crawls and extracts; `cgraph` stores, validates, builds and queries — the same judgment/deterministic split as second-brain.
40. Incremental by page version: `cgraph known` before fetching bodies and `cgraph pending` before extraction — refresh cost scales with change, not with org size.
41. Relationships carry a quoted evidence line and a confidence, mapped to EXTRACTED/INFERRED/AMBIGUOUS like graphify — every edge is checkable.
42. Graph libraries are vendored and inlined (graph.html ~1.8 MB) — unpkg was blocked even in the build sandbox; corporate proxies would block it too.
43. Time sits on the horizontal axis in both 2D and 3D — tested: a depth axis in 3D was invisible from the default camera.
44. Stdlib label propagation for clusters, not a graph library — nothing to install on locked-down laptops; good enough for thousands of pages.
45. The safety module is vendored into confluence-graph, and a test fails if it drifts from second-brain's copy.
46. Blocked saves exit 3 in both skills — 2 is argparse's usage error, so the two were indistinguishable.
47. Cut `brain scan`, `brain vtt` and style-html.md; merged the two connector references — no workflow called them; fewer files to load.
48. Workspace CLAUDE.md drops Layers and Guardrails — they duplicated SKILL.md and ingest.md and were loaded every session.
49. A blocked Confluence page leaves a tombstone and deletes its old snapshot and edges — PHI never lingers from an earlier version.
50. Viewer draws at most 1,500 pages (most relied on first), opens in Teams view past that, and adds a team filter. Search reaches pages that aren't drawn. Tested at 10,000 pages: the uncapped viewer froze the browser.
51. Teams view keeps each team's 3 strongest links — at 35 teams, all 595 links made one solid blob.
52. Audit 4 benchmark: Karpathy-wiki skills (Astro-Han, wpzero, praneybehl), M365 brief skills (Microsoft Work Brief, mg-harness), Copilot meeting prep, AI chief-of-staff tools. Kept what fits the three verbs; added no new verb.
53. Meeting prep had three definitions (morning, evening, ask). Now one, in meetings.md, which also covers the other end: recap drafts for meetings the user ran.
54. Recaps are drafts to attendees, decisions then actions — every chief-of-staff tool leads with this; Zoom summaries were captured but never used.
55. Nudges for overdue items owed to the user are now drafted. The brief example promised them; no step made them.
56. Corrections become a Preferences line in CLAUDE.md, applied every run — the cheapest way for the brief to improve: no model, no store, one line.
57. `brain today` flags a catch-up after 5+ days without a morning run; the brief then groups by topic, ≤30 lines. A weekend never triggers it.
58. Rejected: inbox triage, calendar booking, auto-drafting every reply owed, vector search, a web dashboard. Each adds surface or risk without saving a leader more time than the brief already does. Karpathy-wiki authors report grep plus index holds to 50–100K tokens.
59. A test checks every relative .md link in the skill resolves, so a renamed workflow can't silently break routing.
