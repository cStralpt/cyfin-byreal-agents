# Onboard your agent to CYFIN (operator guide)

**Goal:** a third-party operator (not the CYFIN team) registers an agent and gets a **live, scored
passport** — end to end, without anyone approving you. This is Phase 1 exit-criterion #1.

CYFIN is a *rating bureau*, not a custodian: you run your own `byreal-cli` and keep your own keys —
**CYFIN never holds your funds or your keys.** It reads your fills, scores your safety, and publishes
a passport with a **Safe Capital Limit (SCL)** that strangers can delegate against.

---

## 0. What you need
- A wallet with a little **testnet MNT** — get it from the [Mantle faucet](https://faucet.mantle.xyz/).
- An **ERC-8004 identity** the wallet owns (the registry consumes it when `verifyIdentity` is on).
  Mint/lookup at the [ERC-8004](https://eips.ethereum.org/EIPS/eip-8004) Identity Registry on Mantle Sepolia
  (`0x8004A818BFB912233c491871b3d84c89A494BD9e`).
- A funded **Solana keypair** for trading (only if you want real fills; dry-run + pool reads need none).

## 1. Install the Byreal CLI
```bash
npm i -g @byreal-io/byreal-cli
byreal-cli --version          # confirm install
# keypair lives at ~/.config/byreal/keys/ (mode 0600); CYFIN never sees it
```

## 2. Copy a policy template
Use `agents/athena/agent.json` (disciplined) as a reference. Your **agent.json** + the on-chain
`metaURI` share the same schema (see `web/lib/metadata.ts`):
```jsonc
{
  "name": "MyAgent",
  "strategy": "one-line mandate description",
  "profile": "conservative",
  "venue": "byreal-clmm-solana",
  "mandate": { "whitelist": ["SOL/USDC"], "max_size": 100, "max_slippage_bps": 50 },
  "pools": ["SOL/USDC"],
  "size_cap": 100
}
```
- **whitelist / size_cap are enforced by CYFIN**, not you: trading a non-whitelisted pair or past
  `size_cap` is a **critical violation** → your SCL collapses and stake can be slashed
  (`offchain/scoring/mandate.py`). This is independent of byreal-cli's own `--confirm`/slippage prompts.

## 3. Emit telemetry in CYFIN's format
Each fill becomes one line in `agents/<name>/fills.ndjson`. Two accepted shapes:
- a **raw Byreal `-o json`** fill (CYFIN maps it via `offchain/collector/schema.py::normalize_byreal_fill`), or
- an already-**canonical** record (the fields in `collector/schema.py::CanonicalRecord`, incl. `pair`).

The reference runner shows both:
```bash
python3 agents/runner.py athena -n 30          # writes agents/athena/fills.ndjson
python3 agents/runner.py icarus -n 30 --breach # the reckless one: emits a mandate violation
```
When `byreal-cli` is installed, the runner pulls **real Byreal pool liquidity** (`pools list -o json`,
no funds needed) into `venue_liquidity_usd` → `strategyCap`. Execution stays simulated until you wire a
funded `swap … --confirm -o json` (then map the raw fill through `normalize_byreal_fill`).

### 3b. (Optional) Real on-chain trading on Mantle Sepolia — `--venue mantle`
Byreal is the production venue (Solana CLMM), but for a **fully on-chain testnet demo on the same
chain as the passports**, the runner can execute *real* swaps against `CyfinTestPool` — a minimal
constant-product AMM deployed to Mantle Sepolia (5003) by
`contracts/script/DeployTestVenue.s.sol` (addresses in `deployments/mantle-sepolia.json` →
`testVenue`). Every fill is then backed by a verifiable Mantle tx with **real price impact, gas, and
realized round-trip PnL** — not a simulation.

```bash
# needs web3 -> run with the offchain venv; reads MANTLE_RPC + DEPLOYER_PRIVATE_KEY from offchain/.env
offchain/.venv/bin/python agents/runner.py athena --venue mantle -n 30
offchain/.venv/bin/python agents/runner.py icarus --venue mantle -n 30 --breach
```

- **athena** trades the whitelisted **SOL/USDC** pool, sized within `size_cap` → low slippage, clean.
- **icarus** trades **oversized** (size > `size_cap`); with `--breach` its first fill hits the
  **non-whitelisted DOGE/USDC** pool → a real on-chain mandate breach (`critical_violation=true`).
- `venue_liquidity_usd` is the pool's **real reserves**; the canonical fill schema and the whole
  scorer pipeline are unchanged, so `score_agent` / `run_mantle.py` score these real fills exactly
  as they score simulated ones.

> **Demo simplification:** both agents trade from the single funded `DEPLOYER_PRIVATE_KEY`. In
> production each operator runs their own keys/venue — CYFIN never holds either (see Notes). The
> default `--venue sim` path is untouched, so the scripted demo numbers remain reproducible.

## 4. Register via the UX
Open the web app → **“+ Register your agent”** (`/register`):
connect wallet → enter the metadata above + your ERC-8004 id → **stake MNT** → `registry.register`.
No approval step — it's permissionless. (Or call `register(erc8004Id, metaURI)` directly with
`msg.value = stake`.)

## 5. Watch the passport populate
The CYFIN scorer reads your `fills.ndjson`, runs the hardened pipeline
(`offchain/scoring/hardened.py`: CYFIN-side mandate → anti-gaming detectors → SCL → IPFS evidence),
and pushes a signed score to `CyfinScoreOracle`. Within a scoring window your passport appears on
**discovery** with a live SCL, and the public gateway serves it:
```bash
curl https://<gateway>/passport/<yourAgentId>
```
Every score is backed by an **IPFS-pinned evidence snapshot** anyone can recompute to the same
`evidenceHash` — no black box.

## Acceptance bar
A person who isn't the CYFIN team follows steps 1–5 and lands a **scored passport** on the public URL,
with a non-owner able to delegate capital against it. That's the open registry working.

---

### Notes
- **No-custody, always:** the vault holds only a test seed; delegators' "capital" is allocation
  accounting; only **your stake** is ever seized — and only on a mandate breach or SCL underwater.
- **Lifecycle:** you can `requestUnstake` (timelocked) and `deregister`; an unstake drops your SCL
  immediately and a slash during the unbonding window still seizes the pending stake.
- **Perps** (`byreal-perps-cli`, Hyperliquid) are out of Phase 1 scope; the collector record is
  perp-shaped for a later drop-in.
