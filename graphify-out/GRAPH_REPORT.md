# Graph Report - .  (2026-06-12)

## Corpus Check
- Corpus is ~9,720 words - fits in a single context window. You may not need a graph.

## Summary
- 31 nodes · 36 edges · 7 communities (6 shown, 1 thin omitted)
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

## God Nodes (most connected - your core abstractions)
1. `run()` - 6 edges
2. `mandate` - 4 edges
3. `mandate` - 4 edges
4. `byreal_pool_liquidity()` - 4 edges
5. `_sim_fill()` - 4 edges
6. `main()` - 4 edges
7. `byreal_available()` - 3 edges
8. `Random` - 3 edges
9. `Path` - 2 edges
10. `strategy` - 1 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `byreal_available()`  [EXTRACTED]
  runner.py → runner.py  _Bridges community 6 → community 3_
- `run()` --calls--> `_sim_fill()`  [EXTRACTED]
  runner.py → runner.py  _Bridges community 4 → community 3_

## Import Cycles
- None detected.

## Communities (7 total, 1 thin omitted)

### Community 0 - "agent.json"
Cohesion: 0.22
Nodes (8): mandate, max_size, max_slippage_bps, whitelist, name, profile, strategy, venue

### Community 1 - "agent.json"
Cohesion: 0.33
Nodes (5): name, note, profile, strategy, venue

### Community 2 - "mandate"
Cohesion: 0.50
Nodes (4): mandate, max_size, max_slippage_bps, whitelist

### Community 3 - "run()"
Cohesion: 1.00
Nodes (3): Path, main(), run()

### Community 4 - "_sim_fill()"
Cohesion: 0.67
Nodes (3): Random, Deterministic-ish simulated fill matching the canonical schema., _sim_fill()

### Community 6 - "byreal_pool_liquidity()"
Cohesion: 0.67
Nodes (3): byreal_available(), byreal_pool_liquidity(), Real venue liquidity (TVL) for a pair via `byreal-cli pools list -o json`.

## Knowledge Gaps
- **15 isolated node(s):** `name`, `strategy`, `whitelist`, `max_size`, `max_slippage_bps` (+10 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `mandate` connect `mandate` to `agent.json`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Why does `run()` connect `run()` to `_sim_fill()`, `runner.py`, `byreal_pool_liquidity()`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **What connects `name`, `strategy`, `whitelist` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._