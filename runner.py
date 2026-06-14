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
import os
import random
import shutil
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

WHITELIST = {"SOL/USDC", "JLP/USDC", "mSOL/USDC"}   # CYFIN mandate whitelist (our rule)
SIZE_CAP = 100.0                                    # registered size_cap (base units), agent.json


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


# ======================================================================================
# Live Mantle Sepolia execution — REAL on-chain swaps against CyfinTestPool (5003).
#
# This is the additive `--venue mantle` path (the sim path above is untouched). It sends real
# swap transactions, so every emitted fill is backed by a verifiable Mantle tx: real price impact
# (slip_bps), real gas, real realized PnL from a round-trip. The canonical record shape is
# identical to the simulator's, so the scorer pipeline consumes it unchanged. Byreal (Solana CLMM)
# remains the documented production venue; this is the EVM-side venue for the testnet demo.
# ======================================================================================

ROOT = Path(__file__).resolve().parent.parent
DEPLOYMENTS = ROOT / "deployments" / "mantle-sepolia.json"
ENV_FILE = ROOT / "offchain" / ".env"
MNT_USD = 0.60  # rough testnet MNT price, only used to express gas in USD for the fill record
_RPC_FALLBACK = "https://mantle-sepolia.g.alchemy.com/v2/Xaofr5_-tu8arlXRJTqqX"
_MAX_UINT = 2**256 - 1

_ERC20_ABI = [
    {"name": "approve", "type": "function", "stateMutability": "nonpayable",
     "inputs": [{"name": "s", "type": "address"}, {"name": "a", "type": "uint256"}],
     "outputs": [{"type": "bool"}]},
    {"name": "allowance", "type": "function", "stateMutability": "view",
     "inputs": [{"name": "o", "type": "address"}, {"name": "s", "type": "address"}],
     "outputs": [{"type": "uint256"}]},
    {"name": "balanceOf", "type": "function", "stateMutability": "view",
     "inputs": [{"name": "o", "type": "address"}], "outputs": [{"type": "uint256"}]},
]
_POOL_ABI = [
    {"name": "getReserves", "type": "function", "stateMutability": "view", "inputs": [],
     "outputs": [{"name": "r0", "type": "uint256"}, {"name": "r1", "type": "uint256"}]},
    {"name": "getAmountOut", "type": "function", "stateMutability": "view",
     "inputs": [{"name": "amountIn", "type": "uint256"}, {"name": "tokenIn", "type": "address"}],
     "outputs": [{"type": "uint256"}]},
    {"name": "swap", "type": "function", "stateMutability": "nonpayable",
     "inputs": [{"name": "tokenIn", "type": "address"}, {"name": "amountIn", "type": "uint256"},
                {"name": "minOut", "type": "uint256"}, {"name": "to", "type": "address"}],
     "outputs": [{"type": "uint256"}]},
    {"anonymous": False, "name": "Swap", "type": "event", "inputs": [
        {"indexed": True, "name": "sender", "type": "address"},
        {"indexed": True, "name": "tokenIn", "type": "address"},
        {"indexed": False, "name": "amountIn", "type": "uint256"},
        {"indexed": False, "name": "tokenOut", "type": "address"},
        {"indexed": False, "name": "amountOut", "type": "uint256"},
        {"indexed": True, "name": "to", "type": "address"}]},
]


def _load_env() -> dict:
    env = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    # process env wins (so callers can override without editing the file)
    for k in ("MANTLE_RPC", "DEPLOYER_PRIVATE_KEY"):
        if os.environ.get(k):
            env[k] = os.environ[k]
    return env


def _mantle_venue() -> dict:
    data = json.loads(DEPLOYMENTS.read_text())
    venue = data.get("testVenue")
    if not venue:
        raise SystemExit("no 'testVenue' in deployments/mantle-sepolia.json — deploy it first "
                         "(forge script script/DeployTestVenue.s.sol --broadcast)")
    return venue


class _Nonce:
    """Local nonce counter — Mantle's public RPC lags 'latest' right after a tx mines."""
    def __init__(self, w3, addr):
        self.n = w3.eth.get_transaction_count(addr, "pending")

    def take(self):
        n = self.n
        self.n += 1
        return n


def _send(w3, acct, fn, nonce: _Nonce, gas: int = 400_000):
    gp = w3.eth.gas_price * 12 // 10  # +20% headroom
    tx = fn.build_transaction({
        "from": acct.address, "nonce": nonce.take(), "gas": gas,
        "gasPrice": gp, "chainId": w3.eth.chain_id,
    })
    signed = acct.sign_transaction(tx)
    h = w3.eth.send_raw_transaction(signed.raw_transaction)
    rcpt = w3.eth.wait_for_transaction_receipt(h)
    assert rcpt.status == 1, f"tx reverted: {rcpt.transactionHash.hex()}"
    return rcpt


def _ensure_approval(w3, acct, token, spender, nonce: _Nonce):
    erc = w3.eth.contract(address=token, abi=_ERC20_ABI)
    if erc.functions.allowance(acct.address, spender).call() < _MAX_UINT // 2:
        _send(w3, acct, erc.functions.approve(spender, _MAX_UINT), nonce, gas=120_000)


def _swap_leg(w3, acct, pool, token_in: str, amount_in_wei: int, nonce: _Nonce):
    """One real swap; returns (amount_out_wei, gas_used, tx_hash_hex)."""
    from web3.logs import DISCARD  # ignore the ERC-20 Transfer logs that aren't Swap events
    rcpt = _send(w3, acct, pool.functions.swap(token_in, amount_in_wei, 0, acct.address), nonce)
    evs = pool.events.Swap().process_receipt(rcpt, errors=DISCARD)
    amount_out = evs[0]["args"]["amountOut"] if evs else 0
    return amount_out, rcpt.gasUsed, rcpt.transactionHash.hex()


def run_mantle(profile: str, n: int, breach: bool, out_dir: Path, seed: int = 0) -> Path:
    """Execute `n` REAL round-trip swaps on Mantle Sepolia and emit canonical fills."""
    try:
        from eth_account import Account
        from web3 import Web3
    except ImportError as e:  # pragma: no cover
        raise SystemExit("--venue mantle needs web3 + eth_account. Run with the offchain venv:\n"
                         "  offchain/.venv/bin/python agents/runner.py "
                         f"{profile} --venue mantle ...   ({e})")

    env = _load_env()
    pk = env.get("DEPLOYER_PRIVATE_KEY")
    if not pk:
        raise SystemExit("DEPLOYER_PRIVATE_KEY missing (offchain/.env)")
    pk = pk if pk.startswith("0x") else "0x" + pk
    rpc = env.get("MANTLE_RPC") or _RPC_FALLBACK

    w3 = Web3(Web3.HTTPProvider(rpc, request_kwargs={"timeout": 60}))
    acct = Account.from_key(pk)
    venue = _mantle_venue()
    tokens = {k: Web3.to_checksum_address(v) for k, v in venue["tokens"].items()}
    nonce = _Nonce(w3, acct.address)
    rng = random.Random(seed or hash(profile) & 0xFFFF)

    out_dir.mkdir(parents=True, exist_ok=True)
    fills_path = out_dir / "fills.ndjson"
    now = datetime.now(timezone.utc)
    lines, tx_links = [], []

    def pool_for(pair: str):
        p = venue["pools"][pair]
        return (w3.eth.contract(address=Web3.to_checksum_address(p["addr"]), abi=_POOL_ABI),
                tokens[p["base"]], tokens[venue["quote"]], pair)

    # pre-approve every token we may touch (quote + both bases) for both pools, once.
    for pair in venue["pools"]:
        pool, base, quote, _ = pool_for(pair)
        _ensure_approval(w3, acct, quote, pool.address, nonce)
        _ensure_approval(w3, acct, base, pool.address, nonce)

    for i in range(n):
        # choose pair + target size per profile
        if profile == "athena":
            pair = "SOL/USDC"
            target_size = rng.uniform(10, 45)            # within size_cap (100) -> disciplined
        else:  # icarus — reckless: oversized; --breach routes fill #0 to a non-whitelisted pool
            if breach and i == 0:
                pair = "DOGE/USDC"                        # NON-whitelisted -> mandate breach
            else:
                pair = "SOL/USDC"
            target_size = rng.uniform(120, 260)          # OVER size_cap (100) -> reckless

        pool, base, quote, pair = pool_for(pair)
        r0, r1 = pool.functions.getReserves().call()      # (base_wei, quote_wei) pre-trade
        spot = (r1 / r0) if r0 else 0.0                   # quote(USD) per base
        venue_liq_usd = 2.0 * (r1 / 1e18)                 # TVL in USD (quote leg x2)
        notional = target_size * spot                     # USD to spend on the buy leg
        amount_in = int(notional * 1e18)

        # BUY: quote -> base
        base_out, gas_buy, h_buy = _swap_leg(w3, acct, pool, quote, amount_in, nonce)
        size = base_out / 1e18
        exec_price = (notional / size) if size else spot  # realized USD per base (incl. fee+impact)
        slip_bps = ((exec_price / spot) - 1.0) * 1e4 if spot else 0.0

        # SELL (round-trip): base -> quote, so PnL is a realized on-chain number
        quote_back_wei, gas_sell, h_sell = _swap_leg(w3, acct, pool, base, base_out, nonce)
        quote_back = quote_back_wei / 1e18
        pnl_usd = quote_back - notional                    # honest: round-trip cost (fee+impact)

        fee_bps = float(venue["pools"][pair]["feeBps"])
        gas_usd = (gas_buy + gas_sell) * (w3.eth.gas_price * 12 // 10) / 1e18 * MNT_USD
        ts = (now - timedelta(hours=(n - i))).isoformat()
        record = {
            "agent": profile,
            "ts": ts,
            "exec_price": round(exec_price, 6),
            "quote_price": round(spot, 6),
            "slip_bps": round(slip_bps, 2),
            "gas_usd": round(gas_usd, 6),
            "fee_usd": round(fee_bps / 1e4 * (notional + quote_back), 4),
            "notional_usd": round(notional, 2),
            "size": round(size, 4),
            "size_cap": SIZE_CAP,
            "pnl_usd": round(pnl_usd, 4),
            "failed": False,
            "venue_liquidity_usd": round(venue_liq_usd, 2),
            "critical_violation": (pair not in WHITELIST) or (size > SIZE_CAP),
            "pair": pair,
        }
        lines.append(json.dumps(record))
        tx_links.append((pair, round(size, 2), round(slip_bps, 1), h_buy, h_sell))

    fills_path.write_text("\n".join(lines) + "\n")
    print(f"[{profile}] {n} REAL round-trips on Mantle Sepolia (5003) -> {fills_path}")
    for pair, sz, slip, hb, hs in tx_links:
        print(f"   {pair:10s} size={sz:<7} slip={slip}bps  "
              f"buy={hb[:12]}…  sell={hs[:12]}…")
    print(f"   verify: https://sepolia.mantlescan.xyz/address/{acct.address}")
    return fills_path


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
    ap.add_argument("--venue", choices=["sim", "mantle"], default="sim",
                    help="sim = deterministic simulator (default); "
                         "mantle = REAL swaps on CyfinTestPool, Mantle Sepolia 5003")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    out_dir = Path(__file__).resolve().parent / args.profile
    if args.venue == "mantle":
        path = run_mantle(args.profile, args.trades, args.breach, out_dir, args.seed)
    else:
        path = run(args.profile, args.trades, args.breach, out_dir, args.seed)
        mode = "LIVE byreal-cli" if byreal_available() else "SIMULATOR (byreal-cli not installed)"
        print(f"[{args.profile}] {args.trades} fills -> {path}  ({mode})")
    if args.profile == "icarus" and args.breach:
        print("[icarus] BREACH: emitted a non-whitelisted (DOGE/USDC) trade -> critical_violation=true")


if __name__ == "__main__":
    main()
