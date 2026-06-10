# Graph Report - .  (2026-06-08)

## Corpus Check
- Corpus is ~692 words - fits in a single context window. You may not need a graph.

## Summary
- 31 nodes · 35 edges · 6 communities
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Athena Agent Config|Athena Agent Config]]
- [[_COMMUNITY_Icarus Agent Config|Icarus Agent Config]]
- [[_COMMUNITY_Runner Byreal Integration|Runner: Byreal Integration]]
- [[_COMMUNITY_Icarus Mandate|Icarus Mandate]]
- [[_COMMUNITY_Runner Entrypoint|Runner Entrypoint]]
- [[_COMMUNITY_Fill Simulator|Fill Simulator]]

## God Nodes (most connected - your core abstractions)
1. `run()` - 5 edges
2. `mandate` - 4 edges
3. `mandate` - 4 edges
4. `_sim_fill()` - 4 edges
5. `main()` - 4 edges
6. `byreal_available()` - 3 edges
7. `byreal_pool_liquidity()` - 3 edges
8. `Random` - 3 edges
9. `Path` - 2 edges
10. `strategy` - 1 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `byreal_available()`  [EXTRACTED]
  runner.py → runner.py  _Bridges community 2 → community 4_
- `run()` --calls--> `_sim_fill()`  [EXTRACTED]
  runner.py → runner.py  _Bridges community 5 → community 4_

## Import Cycles
- None detected.

## Communities (6 total, 0 thin omitted)

### Community 0 - "Athena Agent Config"
Cohesion: 0.22
Nodes (8): mandate, max_size, max_slippage_bps, whitelist, name, profile, strategy, venue

### Community 1 - "Icarus Agent Config"
Cohesion: 0.33
Nodes (5): name, note, profile, strategy, venue

### Community 2 - "Runner: Byreal Integration"
Cohesion: 0.40
Nodes (5): byreal_available(), byreal_pool_liquidity(), NOYA agent runner — the thin decide -> execute -> emit loop (Phase 0 spec §3.1)., Read venue liquidity via `byreal-cli pools` (-o json). None if CLI unavailable., # NOTE: when byreal-cli is installed + funded, replace _sim_fill with a real

### Community 3 - "Icarus Mandate"
Cohesion: 0.50
Nodes (4): mandate, max_size, max_slippage_bps, whitelist

### Community 4 - "Runner Entrypoint"
Cohesion: 1.00
Nodes (3): Path, main(), run()

### Community 5 - "Fill Simulator"
Cohesion: 0.67
Nodes (3): Random, Deterministic-ish simulated fill matching the canonical schema., _sim_fill()

## Knowledge Gaps
- **15 isolated node(s):** `name`, `strategy`, `whitelist`, `max_size`, `max_slippage_bps` (+10 more)
  These have ≤1 connection - possible missing edges or undocumented components.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `mandate` connect `Icarus Mandate` to `Icarus Agent Config`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **What connects `name`, `strategy`, `whitelist` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._