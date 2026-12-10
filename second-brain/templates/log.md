# Log

Append-only. Each entry: `## [YYYY-MM-DD] op | title` (ops: setup, collect, ingest, query, lint, approvals, boss, brief, review, graph).
Recent activity: `grep "^## \[" wiki/log.md | tail -20`
