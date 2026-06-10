# Graph Report - agents  (2026-06-10)

## Corpus Check
- 16 files · ~9,720 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 106 nodes · 98 edges · 17 communities (11 shown, 6 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `de5c034e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Athena Agent Config|Athena Agent Config]]
- [[_COMMUNITY_Icarus Agent Config|Icarus Agent Config]]
- [[_COMMUNITY_Runner Byreal Integration|Runner: Byreal Integration]]
- [[_COMMUNITY_Icarus Mandate|Icarus Mandate]]
- [[_COMMUNITY_Runner Entrypoint|Runner Entrypoint]]
- [[_COMMUNITY_Fill Simulator|Fill Simulator]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]
- [[_COMMUNITY_Community 16|Community 16]]

## God Nodes (most connected - your core abstractions)
1. `What You Must Do When Invoked` - 11 edges
2. `/graphify` - 10 edges
3. `Onboard your agent to NOYA (operator guide)` - 8 edges
4. `graphify reference: extra exports and benchmark` - 7 edges
5. `run()` - 6 edges
6. `graphify reference: query, path, explain` - 5 edges
7. `mandate` - 4 edges
8. `mandate` - 4 edges
9. `byreal_pool_liquidity()` - 4 edges
10. `_sim_fill()` - 4 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (17 total, 6 thin omitted)

### Community 0 - "Athena Agent Config"
Cohesion: 0.22
Nodes (8): mandate, max_size, max_slippage_bps, whitelist, name, profile, strategy, venue

### Community 1 - "Icarus Agent Config"
Cohesion: 0.20
Nodes (9): mandate, max_size, max_slippage_bps, whitelist, name, note, profile, strategy (+1 more)

### Community 2 - "Runner: Byreal Integration"
Cohesion: 0.29
Nodes (11): Path, Random, byreal_available(), byreal_pool_liquidity(), main(), NOYA agent runner — the thin decide -> execute -> emit loop (Phase 0 spec §3.1)., # NOTE: when byreal-cli is installed + funded, replace _sim_fill with a real, Real venue liquidity (TVL) for a pair via `byreal-cli pools list -o json`. (+3 more)

### Community 3 - "Icarus Mandate"
Cohesion: 0.14
Nodes (14): Part A - Structural extraction for code files, Part B - Semantic extraction (parallel subagents), Part C - Merge AST + semantic into final extraction, Step 0 - GitHub repos and multi-path merge (only if a URL or several paths), Step 1 - Ensure graphify is installed, Step 2.5 - Video and audio (only if video files detected), Step 2 - Detect files, Step 3 - Extract entities and relationships (+6 more)

### Community 4 - "Runner Entrypoint"
Cohesion: 0.20
Nodes (9): For /graphify add and --watch, For /graphify query, For the commit hook and native CLAUDE.md integration, For --update and --cluster-only, /graphify, Honesty Rules, Interpreter guard for subcommands, Usage (+1 more)

### Community 5 - "Fill Simulator"
Cohesion: 0.25
Nodes (7): graphify reference: extra exports and benchmark, Step 6b - Wiki (only if --wiki flag), Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag), Step 7b - SVG export (only if --svg flag), Step 7c - GraphML export (only if --graphml flag), Step 7d - MCP server (only if --mcp flag), Step 8 - Token reduction benchmark (only if total_words > 5000)

### Community 6 - "Community 6"
Cohesion: 0.33
Nodes (5): For /graphify explain, For /graphify path, graphify reference: query, path, explain, Step 0 — Constrained query expansion (REQUIRED before traversal), Step 1 — Traversal

### Community 7 - "Community 7"
Cohesion: 0.50
Nodes (3): For /graphify add, For --watch, graphify reference: add a URL and watch a folder

### Community 8 - "Community 8"
Cohesion: 0.50
Nodes (3): For git commit hook, For native CLAUDE.md integration, graphify reference: commit hook and native CLAUDE.md integration

### Community 9 - "Community 9"
Cohesion: 0.50
Nodes (3): For --cluster-only, For --update (incremental re-extraction), graphify reference: incremental update and cluster-only

### Community 16 - "Community 16"
Cohesion: 0.20
Nodes (9): 0. What you need, 1. Install the Byreal CLI, 2. Copy a policy template, 3. Emit telemetry in NOYA's format, 4. Register via the UX, 5. Watch the passport populate, Acceptance bar, Notes (+1 more)

## Knowledge Gaps
- **64 isolated node(s):** `PreToolUse`, `name`, `strategy`, `whitelist`, `max_size` (+59 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `What You Must Do When Invoked` connect `Icarus Mandate` to `Runner Entrypoint`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Why does `/graphify` connect `Runner Entrypoint` to `Icarus Mandate`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **What connects `PreToolUse`, `name`, `strategy` to the rest of the system?**
  _68 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Icarus Mandate` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._