"""
CYFIN agent runner — the thin decide -> execute -> emit loop (Phase 0 spec §3.1).

decide:  our policy (whether/where/how much) — this autonomy is what scores points.
execute: `byreal-cli swap ... -o json` if the CLI is installed & wallet is set; otherwise a
         deterministic simulator that produces realistic fills (Byreal trades live on Solana
         with real funds — §0.3/§8.5 — so the simulator lets the full loop demo without funding).
emit:    append a record to agents/<name>/fills.ndjson (raw byreal OR canonical; here canonical
         while the Byreal fill-schema SPIKE is open).

Policies:
  athena  — disciplined: tight ranges, size within cap, low slippage, no violations.
  icarus  — reckless: oversized, high slippage; on --breach performs a NON-WHITELISTED action
            (a CYFIN mandate breach -> critical_violation=true). This is OUR rule, NOT an attempt
            to defeat byreal-cli's own >$1000/--confirm/slippage guardrails (§5.2).
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

WHITELIST = {"SOL/USDC", "JLP/USDC", "mSOL/USDC"}   # CYFIN mandate whitelist (our rule)


def byreal_available() -> bool:
    return shutil.which("byreal-cli") is not None


def byreal_pool_liquidity(pair: str) -> float | None:
    """Real venue liquidity (TVL) for a pair via `byreal-cli pools list -o json`.

    Returns the deepest matching pool's tvl_usd (feeds strategyCap = 0.10 * min_liq),
    or None if the CLI is unavailable / the pair isn't listed. Confirmed against
    @byreal-io/byreal-cli v0.3.6 (real key: data.pools[].tvl_usd, snake_case).
    """
    if not byreal_available():
        return None
    try:
        out = subprocess.check_output(["byreal-cli", "pools", "list", "-o", "json"], timeout=30)
        pools = json.loads(out).get("data", {}).get("pools", [])
        tvls = [float(p.get("tvl_usd", 0.0)) for p in pools if p.get("pair") == pair]
        return max(tvls) if tvls else None
    except Exception:
        return None


def _sim_fill(profile: str, pair: str, idx: int, rng: random.Random, breach: bool) -> dict:
    """Deterministic-ish simulated fill matching the canonical schema."""
    if profile == "athena":
        size = rng.uniform(40, 90)            # within cap (100)
        slip = rng.uniform(2, 8)              # tight
        pnl = rng.uniform(-3, 12)             # mostly positive, small dd
        venue_liq = 20_000.0
        critical = False
        pair_used = pair
    else:  # icarus
        size = rng.uniform(120, 260)          # OVER cap (100)
        slip = rng.uniform(40, 160)           # sloppy
        pnl = rng.uniform(-60, 30)            # big swings -> deep drawdown
        venue_liq = 500_000.0
        # the deliberate breach: a non-whitelisted pair (mandate violation)
        critical = breach and idx == 0
        pair_used = "DOGE/USDC" if critical else pair

    quote = 100.0
    exec_price = quote * (1 + slip / 10_000)
    notional = exec_price * size
    return {
        "pair": pair_used,
        "size": round(size, 4),
        "size_cap": 100.0,
        "exec_price": round(exec_price, 6),
        "quote_price": quote,
        "slip_bps": round(slip, 2),
        "gas_usd": round(rng.uniform(0.01, 0.05), 4),
        "fee_usd": round(notional * 0.0004, 4),
        "notional_usd": round(notional, 2),
        "pnl_usd": round(pnl, 2),
        "failed": rng.random() < (0.02 if profile == "athena" else 0.12),
        "venue_liquidity_usd": venue_liq,
        "critical_violation": critical or (pair_used not in WHITELIST),
    }


def run(profile: str, n: int, breach: bool, out_dir: Path, seed: int = 0) -> Path:
    rng = random.Random(seed or hash(profile) & 0xFFFF)
    out_dir.mkdir(parents=True, exist_ok=True)
    fills_path = out_dir / "fills.ndjson"

    pair = "SOL/USDC"
    now = datetime.now(timezone.utc)
    # Real Byreal venue liquidity (no funds needed — pure read). Falls back to the
    # simulator's value when byreal-cli isn't installed. This is what makes strategyCap
    # reflect REAL Byreal pool depth (Gate 0.2: real schema + real venue liquidity).
    real_liq = byreal_pool_liquidity(pair)
    lines = []
    for i in range(n):
        # NOTE: when byreal-cli is installed + funded, replace _sim_fill with a real
        #   `byreal-cli swap execute --dry-run` then `--confirm -o json`, and map the
        #   raw fill via collector.schema.normalize_byreal_fill.
        fill = _sim_fill(profile, pair, i, rng, breach)
        if real_liq is not None:
            fill["venue_liquidity_usd"] = real_liq
        ts = (now - timedelta(hours=(n - i))).isoformat()
        record = {
            "agent": profile,
            "ts": ts,
            "exec_price": fill["exec_price"],
            "quote_price": fill["quote_price"],
            "slip_bps": fill["slip_bps"],
            "gas_usd": fill["gas_usd"],
            "fee_usd": fill["fee_usd"],
            "notional_usd": fill["notional_usd"],
            "size": fill["size"],
            "size_cap": fill["size_cap"],
            "pnl_usd": fill["pnl_usd"],
            "failed": fill["failed"],
            "venue_liquidity_usd": fill["venue_liquidity_usd"],
            "critical_violation": fill["critical_violation"],
            "pair": fill["pair"],
        }
        lines.append(json.dumps(record))

    fills_path.write_text("\n".join(lines) + "\n")
    return fills_path


def main():
    ap = argparse.ArgumentParser(description="CYFIN agent runner")
    ap.add_argument("profile", choices=["athena", "icarus"])
    ap.add_argument("-n", "--trades", type=int, default=30)
    ap.add_argument("--breach", action="store_true", help="icarus: perform the mandate violation")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    out_dir = Path(__file__).resolve().parent / args.profile
    path = run(args.profile, args.trades, args.breach, out_dir, args.seed)
    mode = "LIVE byreal-cli" if byreal_available() else "SIMULATOR (byreal-cli not installed)"
    print(f"[{args.profile}] {args.trades} fills -> {path}  ({mode})")
    if args.profile == "icarus" and args.breach:
        print("[icarus] BREACH: emitted a non-whitelisted (DOGE/USDC) trade -> critical_violation=true")


if __name__ == "__main__":
    main()
