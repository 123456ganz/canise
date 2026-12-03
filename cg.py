"""Canise - thin CoinGecko API client (stdlib only).

* key comes from the environment / .env, never logged
* rate limiter (Analyst plan = 500 req/min) + retry on 429/5xx
* small TTL cache so repeated scans do not burn credits
"""
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))


def load_env(path=os.path.join(ROOT, ".env")):
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()

ENV = os.environ.get("COINGECKO_ENV", "pro").lower()
BASE = "https://pro-api.coingecko.com/api/v3" if ENV == "pro" else "https://api.coingecko.com/api/v3"
HEADER = "x-cg-pro-api-key" if ENV == "pro" else "x-cg-demo-api-key"

_lock = threading.Lock()
_last = [0.0]
_cache = {}
MIN_GAP = 0.13  # ~7.5 req/s, well under 500 req/min
STATS = {"calls": 0, "cache_hits": 0, "errors": 0}


class CGError(Exception):
    pass


def key():
    k = os.environ.get("COINGECKO_API_KEY", "")
    if not k:
        raise CGError("COINGECKO_API_KEY is not set (see .env.example)")
    return k


def get(path, params=None, ttl=60, tries=4):
    """GET BASE+path. Returns parsed JSON, or None on 404. Raises CGError otherwise."""
    q = urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v is not None})
    url = f"{BASE}{path}" + (f"?{q}" if q else "")
    now = time.time()
    if len(_cache) > 3000:  # keep memory bounded on a long-running server
        for k in [k for k, v in list(_cache.items()) if v[0] <= now]:
            _cache.pop(k, None)
    hit = _cache.get(url)
    if hit and hit[0] > now:
        STATS["cache_hits"] += 1
        return hit[1]
    err = None
    for i in range(tries):
        with _lock:  # serialise request starts, not responses
            wait = MIN_GAP - (time.time() - _last[0])
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.time()
        STATS["calls"] += 1
        req = urllib.request.Request(url, headers={HEADER: key(), "accept": "application/json", "user-agent": "canise/0.1"})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                data = json.loads(r.read().decode("utf-8"))
            _cache[url] = (now + ttl, data)
            return data
        except urllib.error.HTTPError as e:
            if e.code == 404:
                _cache[url] = (now + ttl, None)
                return None
            err = f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(1.5 * (i + 1))
                continue
            if e.code in (401, 403):
                raise CGError(f"{err}: key rejected or endpoint not in your plan ({path})")
            break
        except Exception as e:  # network hiccup
            err = type(e).__name__
            time.sleep(1.0 * (i + 1))
    STATS["errors"] += 1
    raise CGError(f"{err} on {path}")


# ---- Solana onchain helpers -------------------------------------------------
NET = "solana"


def token_info(addr):
    return get(f"/onchain/networks/{NET}/tokens/{addr}/info", ttl=600)


def token_data(addr):
    return get(f"/onchain/networks/{NET}/tokens/{addr}", {"include": "top_pools"}, ttl=60)


def top_holders(addr, n=20):
    return get(f"/onchain/networks/{NET}/tokens/{addr}/top_holders", {"holders": n}, ttl=300)


def holders_chart(addr, days=7):
    return get(f"/onchain/networks/{NET}/tokens/{addr}/holders_chart", {"days": days}, ttl=300)


def top_traders(addr, n=50):
    return get(f"/onchain/networks/{NET}/tokens/{addr}/top_traders", {"traders": n}, ttl=300)


def trades(addr, ttl=30):
    return get(f"/onchain/networks/{NET}/tokens/{addr}/trades", ttl=ttl)


def trending_pools(page=1):
    return get(f"/onchain/networks/{NET}/trending_pools", {"include": "base_token", "page": page, "duration": "24h"}, ttl=120)


def new_pools(page=1):
    return get(f"/onchain/networks/{NET}/new_pools", {"include": "base_token", "page": page}, ttl=120)


def pool_ohlcv(pool, timeframe="hour", aggregate=1, limit=168, token=None):
    """OHLCV candles, newest first: [ts, open, high, low, close, volume]. `token` = mint, so the chart is that token even if it is the quote side."""
    return get(f"/onchain/networks/{NET}/pools/{pool}/ohlcv/{timeframe}",
               {"aggregate": aggregate, "limit": limit, "currency": "usd", "token": token}, ttl=60)


def simple_prices(addrs, ttl=0):
    """Batch price + total reserve for up to many tokens (100 per call). Missing token -> (None, None)."""
    out = {}
    for i in range(0, len(addrs), 100):
        chunk = addrs[i:i + 100]
        d = get(f"/onchain/simple/networks/{NET}/token_price/{','.join(chunk)}",
                {"include_total_reserve_in_usd": "true", "include_inactive_source": "true"}, ttl=ttl)
        a = ((d or {}).get("data") or {}).get("attributes") or {}
        pr, rs = a.get("token_prices") or {}, a.get("total_reserve_in_usd") or {}
        for ad in chunk:
            try:
                p = float(pr[ad]) if pr.get(ad) not in (None, "") else None
                r = float(rs[ad]) if rs.get(ad) not in (None, "") else None
            except (TypeError, ValueError):
                p = r = None
            out[ad] = (p, r)
    return out


def simple_full(addrs, ttl=0):
    """Batch onchain price, pool reserve, market cap and 24h volume (100 tokens per call). Missing value -> None."""
    out = {}
    for i in range(0, len(addrs), 100):
        chunk = addrs[i:i + 100]
        d = get(f"/onchain/simple/networks/{NET}/token_price/{','.join(chunk)}",
                {"include_total_reserve_in_usd": "true", "include_market_cap": "true", "include_24hr_vol": "true",
                 "include_inactive_source": "true"}, ttl=ttl)
        a = ((d or {}).get("data") or {}).get("attributes") or {}
        for ad in chunk:
            row = {}
            for k, f in (("price", "token_prices"), ("liq", "total_reserve_in_usd"), ("mcap", "market_cap_usd"), ("vol", "h24_volume_usd")):
                try:
                    v = (a.get(f) or {}).get(ad)
                    row[k] = float(v) if v not in (None, "") else None
                except (TypeError, ValueError):
                    row[k] = None
            out[ad] = row
    return out


def coin(cid):
    """CoinGecko-listed coin detail (rank, ATH, supply). None if the token has no CoinGecko listing."""
    return get(f"/coins/{cid}", {"localization": "false", "tickers": "false", "community_data": "false",
                                 "developer_data": "false", "sparkline": "false"}, ttl=300)


def sol_context():
    """SOL price + 24h change, and CoinGecko trending coins: market backdrop for the whole page."""
    p = get("/simple/price", {"ids": "solana", "vs_currencies": "usd", "include_24hr_change": "true"}, ttl=60) or {}
    t = get("/search/trending", ttl=300) or {}
    return p.get("solana") or {}, [{"name": x["item"].get("name"), "symbol": x["item"].get("symbol"), "rank": x["item"].get("market_cap_rank")}
                                   for x in (t.get("coins") or [])[:7]]


def pools_top(sort="h24_volume_usd_desc", page=1):
    return get(f"/onchain/networks/{NET}/pools", {"include": "base_token", "sort": sort, "page": page}, ttl=120)


def pools_gainers(page=1):
    """Gainers with real liquidity and volume (Analyst-plan megafilter), so dust pumps do not top the list."""
    return get("/onchain/pools/megafilter", {"networks": NET, "include": "base_token", "page": page, "sort": "h24_price_change_percentage_desc",
                                             "reserve_in_usd_min": 20000, "h24_volume_usd_min": 50000, "h24_tx_count_min": 300}, ttl=120)


def search_pools(q, page=1):
    return get("/onchain/search/pools", {"query": q, "network": NET, "include": "base_token", "page": page}, ttl=60)


def category(cid):
    """CoinGecko category row (market cap, 24h change, volume), e.g. solana-meme-coins."""
    for x in get("/coins/categories", {"order": "market_cap_desc"}, ttl=300) or []:
        if x.get("id") == cid:
            return {"name": x.get("name"), "mcap": x.get("market_cap"), "ch24": x.get("market_cap_change_24h"), "volume": x.get("volume_24h")}
    return None


def key_info():
    """Plan, rate limit and remaining monthly credits of the configured key (no secret in the answer)."""
    k = get("/key", ttl=60) or {}
    return {"plan": k.get("plan"), "per_minute": k.get("rate_limit_request_per_minute"), "monthly": k.get("monthly_call_credit"),
            "used": k.get("current_total_monthly_calls"), "remaining": k.get("current_remaining_monthly_calls")}


def new_coins():
    """Coins CoinGecko listed most recently: [{id, symbol, name, activated_at}]."""
    return get("/coins/list/new", ttl=300) or []


def market_chart(cid, days=30):
    """Price history of a CoinGecko-listed coin: [[ms, price], ...]."""
    return ((get(f"/coins/{cid}/market_chart", {"vs_currency": "usd", "days": days}, ttl=600) or {}).get("prices")) or []


def tokens_multi(addrs, ttl=60):
    """Onchain token data for many tokens (30 per call): {address: {vol, mcap, fdv, liq}}. Used to fill gaps in lists."""
    out = {}
    for i in range(0, len(addrs), 30):
        chunk = addrs[i:i + 30]
        d = get(f"/onchain/networks/{NET}/tokens/multi/{','.join(chunk)}", ttl=ttl) or {}
        for t in d.get("data") or []:
            a = t.get("attributes") or {}
            def num(x):
                try:
                    return float(x) if x not in (None, "") else None
                except (TypeError, ValueError):
                    return None
            out[a.get("address")] = {"vol": num((a.get("volume_usd") or {}).get("h24")), "mcap": num(a.get("market_cap_usd")),
                                     "fdv": num(a.get("fdv_usd")), "liq": num(a.get("total_reserve_in_usd"))}
    return out
