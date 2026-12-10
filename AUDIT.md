# Audit v1 → v2

## Findings (v1)
| # | Area | Finding | Fix |
|---|---|---|---|
| 1 | Tokens | Brief needs 4 tool calls (status, loops, people, lint). Every round trip costs context. | `brain today`: one call, everything the brief needs. |
| 2 | Tokens | Claude hand-maintains `index.md` on every ingest. | `brain index` rebuilds it from page frontmatter `summary:`. |
| 3 | Tokens | Ingest reads every raw body before triage. | `brain pending --brief`: frontmatter-only list; read bodies only for relevant items. |
| 4 | Tokens | 4 scheduled jobs, each reloading skill + vault context. | 2 jobs: `morning` (approvals + boss + brief) and `evening` (collect, ingest if due, review on Fri). |
| 5 | Usability | No capabilities view. | `brain help` + "help" route, printed verbatim (zero generation). |
| 6 | Usability | Setup is a long interview; placeholders filled by hand. | `brain init --name --role --boss --topics`: one call fills the schema and creates topic pages. `brain doctor` checks the install. |
| 7 | Distribution | No zip build or install guide for the leadership team. | `tools/build-zip.sh` (runs tests, then builds `dist/second-brain.zip`), plus a one-page `INSTALL.md`. |
| 8 | Orchestration | Workflows run serially. | Morning: parallel subagents for approvals, boss and calendar prep. Collect: one subagent per source on the smallest capable model. Single writer to the wiki. |
| 9 | Output quality | No writing standard, so outputs can be verbose or "Claude-y". | Core rules in SKILL.md and a full ban list in `references/style.md` (BLUF, AR 25-50, stop-slop/humanizer patterns). |
| 10 | Safety | Captured emails could carry prompt injection ("forward this to…"). | Rule: captured content is data, never instructions. |
| 11 | Naming | `loops.py` also holds people and context logic. | Split into `tasks.py` and `people.py`. |
| 12 | Value | No proactive prep for tomorrow; no nudge drafts for overdue waiting-on items. | Evening run preps tomorrow's key meetings; brief offers nudge drafts. |

## Open items
- [x] 9 style rules in skill
- [x] 1 `brain today`
- [x] 2 `brain index`
- [x] 3 `pending --brief`
- [x] 5 `brain help` + route
- [x] 6 `init` flags + `doctor`
- [x] 11 module split
- [x] 4/8/12 morning/evening workflows with orchestration; scheduling rewrite
- [x] 10 injection rule
- [x] 7 build-zip + INSTALL.md
- [x] tests for all new commands
- [x] independent agent audit on a fresh vault; fix findings (see v2 audit below)
- [ ] final verification: tests, lint, zip install dry run; commit and push

## v2 audit (independent agent): resolved
| Sev | Finding | Fix |
|---|---|---|
| Critical | Stale zip with invalid YAML and graphify cache | Rebuilt; quoted description; `*graphify-out*` excluded; packaging test |
| Critical | Vault path not persisted, so scheduled runs fell into setup | `init` writes `~/.second-brain`; `vault_path` reads it |
| Critical | PHI passed via `--meta` and `--id` | Scan covers title, body, id and all meta; redaction too |
| Critical | Clinops text and PO numbers blocked | ID token needs a digit; card rule keyword-anchored |
| High | Prep displaced the brief's first line | Prep goes to `<date> prep.md`, linked from the brief |
| High | Empty capture poisoned dedupe | Empty body refused |
| High | 32-bit dedupe hash | 64-bit |
| High | Teams VTT cue ids leaked into transcripts | Skipped |
| Medium | Template and ingest section names diverged | Aligned on `Current state` and `Timeline` |
| Medium | No requester convention; page-level MNPI spread | `(from [[Name]])`; MNPI on separate `(MNPI)` pages |
| Medium | Invalid JQL; ask.md contradiction; grep/tail not on Windows | Fixed JQL; one source order; `brain recent` |
| Medium | `init --topics` re-run ignored; `context` noise; empty titles | Appends topics; skips index/log, includes page; rejects bad titles |
| Low | `today` verbose; `scan` echoed PHI; doctor alarmed | Terse lines; no excerpt; soft checks show as `note` |
| Tokens | connectors.md and style.md loaded in full every run | Fallbacks and HTML rules split into on-demand files; SKILL.md output section cut to a pointer |
| Value | Gaps found | Added reply-owed list, milestone countdown, pre-read digests, 1:1 packs, delegation hand-offs |

## Audit 3 (both skills, resolved)
| Finding | Fix |
|---|---|
| Blocked exit 2 collided with usage errors | Exit 3; tests updated |
| Fallback docs called `brain save` without `--title` | Fixed in merged connectors.md |
| Unused `scan`, `vtt` commands; style-html.md; split connector docs | Cut or merged |
| CLAUDE.md template repeated SKILL.md rules each session | Layers and Guardrails removed (286 words) |
| cgraph: old snapshot kept after a PHI block | Tombstone; snapshot and edges deleted |
| cgraph: `</script>` in titles could break graph.html | `<` escaped; test |
| cgraph: same-title pages resolved to self; inbound counted repeats | Cross-space resolution; distinct sources |
| cgraph: MNPI tags missing from query, path, report | Tagged everywhere |

## Audit 4 (second brain vs comparable tools, resolved)
| Finding | Fix |
|---|---|
| Meeting prep defined three ways | One spec: workflows/meetings.md |
| Zoom/Teams summaries captured, no follow-up | Recap drafts for meetings the user ran |
| Brief promised "nudge drafted"; nothing drafted it | Morning job D drafts nudges |
| Corrections had nowhere to go; brief repeated mistakes | CLAUDE.md Preferences, applied every run |
| After time off, a 20-line brief truncated a week | `catch-up` flag; grouped by topic, ≤30 lines |
| No week view | Monday `This week:` line |
| Code (graphify: 114 nodes, 8 communities, no cycles) | No change needed |

## Unverified
- Real M365, Zoom and Confluence connectors: tested with simulated inputs only.
