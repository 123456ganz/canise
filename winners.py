"""Canise - 'what else do the winners hold?'  Cross-token smart-money overlap.

Takes the most profitable non-bot wallets of one token (CoinGecko top traders), reads their token balances (Helius DAS),
prices the overlap with CoinGecko's batch price endpoint, and returns tokens that several of them hold in real size.
"""
import time
from concurrent.futures import ThreadPoolExecutor

import cg
import helius

IGNORE = {"So11111111111111111111111111111111111111112", "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
          "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB"}  # wSOL, USDC, USDT
MIN_USD = 25.0      # a wallet only "holds" a token if its position is worth at least this
MIN_LIQ = 10_000.0  # ignore tokens nobody could sell
_cache = {}


def _holdings(wallet):
    d = helius.rpc("getAssetsByOwner", {"ownerAddress": wallet, "page": 1, "limit": 300,
                                        "displayOptions": {"showFungible": True}}, ttl=600) or {}
    out = {}
    for i in d.get("items") or []:
        if i.get("interface") not in ("FungibleToken", "FungibleAsset"):
            continue
        ti = i.get("token_info") or {}
        md = (i.get("content") or {}).get("metadata") or {}
        try:
            amt = float(ti.get("balance") or 0) / (10 ** int(ti.get("decimals") or 0))
        except (TypeError, ValueError):
            continue
        if amt > 0:
            out[i["id"]] = {"amt": amt, "sym": md.get("symbol") or "?", "name": md.get("name") or ""}
    return out


def overlap(addr, traders, top=10):
    hit = _cache.get(addr)
    if hit and hit[0] > time.time():
        return hit[1]
    wallets = [t["address"] for t in traders if not t.get("bot")][:top]
    with ThreadPoolExecutor(5) as ex:
        held = list(ex.map(lambda w: _safe(w), wallets))
    ok = [h for h in held if h is not None]
    count = {}
    for h in ok:
        for m in h:
            if m != addr and m not in IGNORE:
                count[m] = count.get(m, 0) + 1
    cand = [m for m, c in count.items() if c >= 2]
    rows = []
    if cand:
        prices = {}
        cand = sorted(cand, key=lambda m: -count[m])[:200]
        prices = cg.simple_prices(cand)
        for m in cand:
            p, liq = prices.get(m, (None, None))
            if not p or not liq or liq < MIN_LIQ:
                continue
            vals = [h[m]["amt"] * p for h in ok if m in h]
            real = [v for v in vals if v >= MIN_USD]
            if len(real) < 2:
                continue
            meta = next(h[m] for h in ok if m in h)
            rows.append({"mint": m, "symbol": meta["sym"], "name": meta["name"], "wallets": len(real),
                         "usd": sum(real), "price": p, "liquidity": liq})
    rows.sort(key=lambda r: (-r["wallets"], -r["usd"]))
    res = {"wallets_checked": len(ok), "tokens": rows[:8]}
    _cache[addr] = (time.time() + 600, res)
    return res


def _safe(w):
    try:
        return _holdings(w)
    except Exception:
        return None
