# Graph Report - agents  (2026-06-14)

## Corpus Check
- 16 files · ~11,067 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 119 nodes · 125 edges · 17 communities (11 shown, 6 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_agent.json|agent.json]]
- [[_COMMUNITY_agent.json|agent.json]]
- [[_COMMUNITY_mandate|mandate]]
- [[_COMMUNITY_run()|run()]]
- [[_COMMUNITY__sim_fill()|_sim_fill()]]
- [[_COMMUNITY_runner.py|runner.py]]
- [[_COMMUNITY_byreal_pool_liquidity()|byreal_pool_liquidity()]]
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
2. `run_mantle()` - 10 edges
3. `/graphify` - 10 edges
4. `_Nonce` - 8 edges
5. `Onboard your agent to CYFIN (operator guide)` - 8 edges
6. `graphify reference: extra exports and benchmark` - 7 edges
7. `run()` - 6 edges
8. `_send()` - 5 edges
9. `_swap_leg()` - 5 edges
10. `main()` - 5 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (17 total, 6 thin omitted)

### Community 0 - "agent.json"
Cohesion: 0.22
Nodes (8): mandate, max_size, max_slippage_bps, whitelist, name, profile, strategy, venue

### Community 1 - "agent.json"
Cohesion: 0.20
Nodes (9): mandate, max_size, max_slippage_bps, whitelist, name, note, profile, strategy (+1 more)

### Community 2 - "mandate"
Cohesion: 0.14
Nodes (14): Part A - Structural extraction for code files, Part B - Semantic extraction (parallel subagents), Part C - Merge AST + semantic into final extraction, Step 0 - GitHub repos and multi-path merge (only if a URL or several paths), Step 1 - Ensure graphify is installed, Step 2.5 - Video and audio (only if video files detected), Step 2 - Detect files, Step 3 - Extract entities and relationships (+6 more)

### Community 3 - "run()"
Cohesion: 0.16
Nodes (21): Path, Random, byreal_available(), byreal_pool_liquidity(), _ensure_approval(), _load_env(), main(), _mantle_venue() (+13 more)

### Community 4 - "_sim_fill()"
Cohesion: 0.18
Nodes (10): 0. What you need, 1. Install the Byreal CLI, 2. Copy a policy template, 3. Emit telemetry in CYFIN's format, 3b. (Optional) Real on-chain trading on Mantle Sepolia — `--venue mantle`, 4. Register via the UX, 5. Watch the passport populate, Acceptance bar (+2 more)

### Community 5 - "runner.py"
Cohesion: 0.20
Nodes (9): For /graphify add and --watch, For /graphify query, For the commit hook and native CLAUDE.md integration, For --update and --cluster-only, /graphify, Honesty Rules, Interpreter guard for subcommands, Usage (+1 more)

### Community 6 - "byreal_pool_liquidity()"
Cohesion: 0.25
Nodes (7): graphify reference: extra exports and benchmark, Step 6b - Wiki (only if --wiki flag), Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag), Step 7b - SVG export (only if --svg flag), Step 7c - GraphML export (only if --graphml flag), Step 7d - MCP server (only if --mcp flag), Step 8 - Token reduction benchmark (only if total_words > 5000)

### Community 7 - "Community 7"
Cohesion: 0.33
Nodes (5): For /graphify explain, For /graphify path, graphify reference: query, path, explain, Step 0 — Constrained query expansion (REQUIRED before traversal), Step 1 — Traversal

### Community 8 - "Community 8"
Cohesion: 0.50
Nodes (3): For /graphify add, For --watch, graphify reference: add a URL and watch a folder

### Community 9 - "Community 9"
Cohesion: 0.50
Nodes (3): For git commit hook, For native CLAUDE.md integration, graphify reference: commit hook and native CLAUDE.md integration

### Community 10 - "Community 10"
Cohesion: 0.50
Nodes (3): For --cluster-only, For --update (incremental re-extraction), graphify reference: incremental update and cluster-only

## Knowledge Gaps
- **64 isolated node(s):** `PreToolUse`, `name`, `strategy`, `whitelist`, `max_size` (+59 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `What You Must Do When Invoked` connect `mandate` to `runner.py`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Why does `/graphify` connect `runner.py` to `mandate`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **What connects `PreToolUse`, `name`, `strategy` to the rest of the system?**
  _71 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `mandate` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._