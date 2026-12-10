# graph: see the relationship map

The wiki is linked markdown, so there are two options:
- **Obsidian Graph view**: open the vault in Obsidian and use Graph view (free, instant). Good for browsing.
- **graphify** (if the graphify skill is available): run `/graphify <vault>/wiki --no-viz` or with HTML. It finds communities (clusters of people,
  projects and topics), "god nodes" (the hubs everything routes through) and surprising cross-topic links, and gives you
  `graphify query "<question>"` and `graphify path "<A>" "<B>"`. Use it for questions like "how is X connected to Y" or "who bridges these programs".
  Point it at `wiki/` only, never at `raw/`: raw holds unfiltered captures, and the wiki is already safety-scanned and synthesised.
  The output lands in `graphify-out/`. Keep it inside the vault and never commit or share it.
Afterwards, `brain log graph "<what was explored>"`.
