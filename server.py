"""Canise server (stdlib only).  python server.py  ->  http://127.0.0.1:8787

  GET /api/token?addr=<solana mint>   full analysis of one token
  GET /api/radar                      latest ranked scan of trending + new Solana pools
  GET /api/status                     credits/cache stats and radar freshness (no secrets)
Static UI is served from ./web
"""
import calendar
import json
import mimetypes
import os
import re
import sqlite3
import threading
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cg
import bench
import engine

ROOT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(ROOT, "web")
DB = os.path.join(ROOT, "canise.db")
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8787"))
RADAR_EVERY = int(os.environ.get("RADAR_EVERY", "1800"))  # seconds between automatic radar scans
RADAR_SIZE = int(os.environ.get("RADAR_SIZE", "30"))
ADDR = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")
SKIP = {"So11111111111111111111111111111111111111112", "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
        "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB"}  # wSOL, USDC, USDT

mimetypes.add_type("font/woff2", ".woff2")
_db_lock = threading.Lock()


def db(sql, args=()):
    with _db_lock:
        con = sqlite3.connect(DB)
        try:
            cur = con.execute(sql, args)
            rows = cur.fetchall()
            con.commit()
            return rows
        finally:
            con.close()


db("""CREATE TABLE IF NOT EXISTS snapshots(
    ts INTEGER, addr TEXT, symbol TEXT, price REAL, liquidity REAL, holders REAL,
    score INTEGER, level TEXT, exit_state TEXT, winner_net_pct REAL, holders_24h REAL)""")
try:
    db("ALTER TABLE snapshots ADD COLUMN buy TEXT")
except sqlite3.OperationalError:
    pass
db("CREATE INDEX IF NOT EXISTS snap_addr ON snapshots(addr, ts)")
db("CREATE TABLE IF NOT EXISTS prices(ts INTEGER, addr TEXT, price REAL, reserve REAL)")
db("CREATE INDEX IF NOT EXISTS price_addr ON prices(addr, ts)")

_scan_cache = {}  # addr -> (expires, result)
RADAR = {"items": [], "updated": None, "running": False, "error": None}


def _prune(cache, limit):
    """Drop expired entries, then the oldest ones, so a long-running server does not grow without bound."""
    now = time.time()
    for k in [k for k, v in list(cache.items()) if v[0] <= now]:
        cache.pop(k, None)
    for k in sorted(cache, key=lambda k: cache[k][0])[:max(0, len(cache) - limit)]:
        cache.pop(k, None)


def scan(addr, ttl=120, deep=True):
    if len(_scan_cache) > 400:
        _prune(_scan_cache, 300)
    hit = _scan_cache.get(addr)
    if hit and hit[0] > time.time() and (hit[1].get("deep") or not deep):
        return hit[1]
    r = engine.analyze(addr, deep)
    _scan_cache[addr] = (time.time() + ttl, r)
    return r


def save_snapshot(r):
    if not r.get("ok"):
        return
    m, v, e = r["market"], r["verdict"], r["exit"]
    db("INSERT INTO snapshots(ts,addr,symbol,price,liquidity,holders,score,level,exit_state,winner_net_pct,holders_24h,buy) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
       (r["meta"]["scanned_at"], r["address"], r["token"]["symbol"], m["price"], m["liquidity"], m["holders"],
        v["score"], v["level"], e["state"], e.get("winner_net_pct"), e.get("holders_24h_pct"), r["buy"]["call"]))


def brief(r):
    m, v, e = r["market"], r["verdict"], r["exit"]
    return {"address": r["address"], "token": r["token"], "verdict": v["level"], "score": v["score"], "confidence": v["confidence"],
            "exit": {"state": e["state"], "text": e["text"], "holders_24h_pct": e.get("holders_24h_pct"), "winner_net_pct": e.get("winner_net_pct")},
            "price": m["price"], "liquidity": m["liquidity"], "change24h": m["change24h"], "holders": m["holders"], "age_h": m["age_h"],
            "winner_trades": r["flow"]["winner_trades"], "buy": r["buy"]}


def radar_candidates():
    seen, out = set(), []
    for getter in (cg.trending_pools, cg.new_pools):
        try:
            d = getter() or {}
        except Exception:
            continue
        for p in d.get("data", []):
            tid = (((p.get("relationships") or {}).get("base_token") or {}).get("data") or {}).get("id", "")
            addr = tid.split("_", 1)[-1]
            if addr and addr not in SKIP and addr not in seen and ADDR.match(addr):
                seen.add(addr)
                out.append(addr)
    return out[:RADAR_SIZE]


def track_prices():
    """Record price + liquidity of every token we scanned in the last 72h (outcome data for bench.py)."""
    now = int(time.time())
    addrs = [r[0] for r in db("SELECT DISTINCT addr FROM snapshots WHERE ts > ?", (now - 72 * 3600,))]
    if not addrs:
        return
    got = cg.simple_prices(addrs)
    with _db_lock:
        con = sqlite3.connect(DB)
        con.executemany("INSERT INTO prices VALUES (?,?,?,?)", [(now, a, p, r) for a, (p, r) in got.items()])
        con.commit()
        con.close()


CATALOG = []        # every Solana token CoinGecko lists: {id, symbol, name, address}
CAT_BY_ADDR = {}
MARKET = {}         # coingecko id -> market row
CAT = {"loaded": None, "market": None, "error": None}


def load_catalog():
    d = cg.get("/coins/list", {"include_platform": "true"}, ttl=0) or []
    cat = []
    for c in d:
        a = (c.get("platforms") or {}).get("solana")
        if a and ADDR.match(a):
            cat.append({"id": c["id"], "symbol": c.get("symbol") or "", "name": c.get("name") or "", "address": a})
    CATALOG[:] = cat
    CAT_BY_ADDR.clear()
    CAT_BY_ADDR.update({c["address"]: c for c in cat})
    CAT["loaded"] = int(time.time())


def load_markets():
    ids = [c["id"] for c in CATALOG]
    for i in range(0, len(ids), 250):
        try:
            d = cg.get("/coins/markets", {"vs_currency": "usd", "ids": ",".join(ids[i:i + 250]), "per_page": 250, "price_change_percentage": "1h,24h"}, ttl=0) or []
        except Exception as e:
            CAT["error"] = str(e)
            continue
        for m in d:
            MARKET[m["id"]] = m
    CAT["market"] = int(time.time())


def catalog_loop():
    while True:
        try:
            load_catalog()
            load_markets()
            CAT["error"] = None
        except Exception as e:
            CAT["error"] = str(e)
        time.sleep(1800)


def cat_row(c):
    m = MARKET.get(c["id"]) or {}
    return {"address": c["address"], "name": c["name"], "symbol": c["symbol"].upper(), "image": m.get("image"), "price": _num(m.get("current_price")),
            "ch1h": _num(m.get("price_change_percentage_1h_in_currency")), "ch24h": _num(m.get("price_change_percentage_24h")),
            "volume": _num(m.get("total_volume")), "liquidity": None, "fdv": _num(m.get("market_cap")), "age_h": None,
            "rank": m.get("market_cap_rank"), "listed": True}


SORTS = {"mcap": lambda r: -(r["fdv"] or 0), "volume": lambda r: -(r["volume"] or 0), "ch24h": lambda r: -(r["ch24h"] if r["ch24h"] is not None else -1e12),
         "price": lambda r: -(r["price"] or 0), "name": lambda r: r["name"].lower()}


def live_prices(addrs, ttl=10):
    """One batch call: current onchain price and pool reserve for up to 100 tokens (same source as the token page)."""
    addrs = [a for a in addrs if ADDR.match(a)][:100]
    if not addrs:
        return {}
    return cg.simple_full(addrs, ttl=ttl)


def solana_trending(n=8):
    """Trending Solana tokens (CoinGecko onchain trending pools), junk hidden with the same Legit rules as the list."""
    rows = pool_rows(cg.trending_pools(1), set())
    kc = known_calls()
    for r in rows:
        r["canise"] = kc.get(r["address"])
    vet_unlisted(rows)
    rows = [r for r in rows if r.get("symbol") and is_legit(r)]
    return [{"symbol": r["symbol"], "name": r["name"], "address": r["address"], "ch24h": r["ch24h"]} for r in rows[:n]]


def recent_trades(addr):
    hit = _scan_cache.get(addr)
    winners = set((hit[1] if hit else {}).get("winners") or [])
    out = []
    for tr in ((cg.trades(addr, ttl=10) or {}).get("data") or [])[:20]:
        a = tr.get("attributes") or {}
        try:
            ts_ = calendar.timegm(time.strptime(a.get("block_timestamp"), "%Y-%m-%dT%H:%M:%SZ"))
        except (TypeError, ValueError):
            ts_ = None
        w = a.get("tx_from_address")
        out.append({"ts": ts_, "kind": a.get("kind"), "usd": _num(a.get("volume_in_usd")), "wallet": w, "winner": w in winners, "tx": a.get("tx_hash")})
    return out


def known_calls():
    """address -> Canise call, from the latest radar and any token scanned by hand."""
    out = {}
    for x in RADAR["items"]:
        out[x["address"]] = {"call": x["buy"]["call"], "score": x["buy"]["score"], "state": x["exit"]["state"]}
    for a, (_, r) in list(_scan_cache.items()):
        if r.get("ok"):
            out[a] = {"call": r["buy"]["call"], "score": r["buy"]["score"], "state": r["exit"]["state"]}
    return out


def _int(x, default):
    try:
        return int(x)
    except (TypeError, ValueError):
        return default


def _num(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


def pool_rows(d, seen):
    inc = {i["id"]: i["attributes"] for i in (d or {}).get("included", []) if i.get("type") == "token"}
    rows = []
    for p in (d or {}).get("data", []):
        a = p.get("attributes") or {}
        tid = (((p.get("relationships") or {}).get("base_token") or {}).get("data") or {}).get("id", "")
        addr = tid.split("_", 1)[-1]
        if not addr or addr in SKIP or addr in seen or not ADDR.match(addr):
            continue
        seen.add(addr)
        t = inc.get(tid) or {}
        pc = a.get("price_change_percentage") or {}
        created = a.get("pool_created_at")
        age = None
        if created:
            try:
                age = (time.time() - calendar.timegm(time.strptime(created, "%Y-%m-%dT%H:%M:%SZ"))) / 3600
            except ValueError:
                pass
        ch24 = _num(pc.get("h24"))
        rows.append({"address": addr, "name": t.get("name") or (a.get("name") or "").split(" / ")[0], "symbol": t.get("symbol"),
                     "image": t.get("image_url"), "price": _num(a.get("base_token_price_usd")), "ch1h": _num(pc.get("h1")), "ch24h": ch24,
                     "volume": _num((a.get("volume_usd") or {}).get("h24")), "liquidity": _num(a.get("reserve_in_usd")),
                     "fdv": _num(a.get("fdv_usd")) or _num(a.get("market_cap_usd")), "age_h": age, "pool": a.get("address"), "pool_name": a.get("name")})
    return rows


def enrich(rows):
    """Fill price, liquidity, market cap and volume from one CoinGecko onchain batch call (same source as the token page)."""
    try:
        lp = live_prices([x["address"] for x in rows], ttl=20)
    except Exception:
        return
    for r_ in rows:
        got = lp.get(r_["address"]) or {}
        if got.get("price"):
            r_["price"] = got["price"]
        if got.get("liq"):
            r_["liquidity"] = got["liq"]
        if not r_.get("fdv") and got.get("mcap"):
            r_["fdv"] = got["mcap"]
        if not r_.get("volume") and got.get("vol"):
            r_["volume"] = got["vol"]
    gaps = [r_["address"] for r_ in rows if not r_.get("volume") or not r_.get("fdv")]
    if gaps:
        try:
            tm = cg.tokens_multi(gaps)
        except Exception:
            return
        for r_ in rows:
            t_ = tm.get(r_["address"])
            if not t_:
                continue
            if not r_.get("volume") and t_.get("vol"):
                r_["volume"] = t_["vol"]
            if not r_.get("fdv") and (t_.get("mcap") or t_.get("fdv")):
                r_["fdv"] = t_.get("mcap") or t_.get("fdv")


LEGIT_MIN_LIQ = 10000


def is_legit(r):
    """Hide the obvious junk. Listed on CoinGecko (its own vetting) or a proven onchain token; real liquidity; not an AVOID call by our scan."""
    liq = r.get("liquidity")
    if liq is not None and liq < LEGIT_MIN_LIQ:
        return False
    if (r.get("volume") or 0) < 1000:  # no real trading
        return False
    c = r.get("canise")
    if c and c.get("call") == "AVOID":
        return False
    if r["address"] in CAT_BY_ADDR:
        return True
    vol = r.get("volume") or 0
    if (r.get("age_h") or 0) >= 720 and (liq or 0) >= 250000 and vol >= 50000:
        return True
    # young / unlisted token: needs a high GeckoTerminal quality score, no active mint or freeze authority, and believable liquidity vs volume
    gt = r.get("gt")
    turn = vol / liq if liq else None
    return bool(gt is not None and gt >= 70 and (liq or 0) >= 50000 and vol >= 25000 and not r.get("auth_active") and turn is not None and 0.02 <= turn <= 100)


def vet_unlisted(rows):
    """One cached CoinGecko token-info call per candidate (only those that already pass the cheap liquidity/volume checks)."""
    cand = [r for r in rows if r["address"] not in CAT_BY_ADDR and (r.get("liquidity") or 0) >= 50000 and (r.get("volume") or 0) >= 25000]
    if not cand:
        return

    def one(r):
        try:
            a = ((cg.token_info(r["address"]) or {}).get("data") or {}).get("attributes") or {}
        except Exception:
            return
        r["gt"] = a.get("gt_score")
        r["auth_active"] = any(str(a.get(k)).strip().lower() not in ("no", "none", "null", "") for k in ("mint_authority", "freeze_authority") if a.get(k) is not None)
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(one, cand))


def token_list(kind, page, query, sort="mcap", legit=False):
    page = max(1, min(page, 200))
    legit = bool(legit) and not query  # a search for a specific token always finds it
    seen = set()
    PER = 50
    if query or kind == "all":
        ql = query.lower()
        base = CATALOG
        if query:
            exact = CAT_BY_ADDR.get(query)
            base = [exact] if exact else [c for c in CATALOG if ql in c["name"].lower() or ql in c["symbol"].lower() or ql in c["address"].lower()]
        elif legit:  # CoinGecko market data must show a real market (many catalog entries are dead or dust)
            base = [c for c in CATALOG if ((MARKET.get(c["id"]) or {}).get("market_cap") or 0) >= 100000 and ((MARKET.get(c["id"]) or {}).get("total_volume") or 0) >= 5000]
        rows_all = sorted((cat_row(c) for c in base), key=SORTS.get(sort, SORTS["mcap"]))
        total = len(rows_all)
        rows = rows_all[(page - 1) * PER: page * PER]
        for r_ in rows:
            seen.add(r_["address"])
        if query and page == 1 and len(query) >= 2:  # tokens CoinGecko has not listed yet (new launches): onchain search
            try:
                extra = pool_rows(cg.search_pools(query, 1), seen)
                rows += extra
                total += len(extra)
            except Exception:
                pass
        enrich(rows)
        kc = known_calls()
        for r_ in rows:
            r_["canise"] = kc.get(r_["address"])
        hidden = 0
        if legit:
            n0 = len(rows)
            rows = [r_ for r_ in rows if is_legit(r_)]
            hidden = n0 - len(rows)
        return {"ok": True, "kind": "search" if query else "all", "page": page, "per": PER, "total": total, "more": False, "rows": rows, "legit": legit, "hidden": hidden,
                "catalog": len(CATALOG), "ready": bool(MARKET), "radar_updated": RADAR["updated"]}
    if kind == "listed":  # newest CoinGecko listings that are on Solana
        by_id = {c["id"]: c for c in CATALOG}
        rows = []
        for n in cg.new_coins():
            c = by_id.get(n.get("id"))
            if c:
                r_ = cat_row(c)
                r_["age_h"] = (time.time() - n["activated_at"]) / 3600 if n.get("activated_at") else None
                rows.append(r_)
        enrich(rows)
        kc = known_calls()
        for r_ in rows:
            r_["canise"] = kc.get(r_["address"])
        hidden = 0
        if legit:
            n0 = len(rows)
            rows = [r_ for r_ in rows if is_legit(r_)]
            hidden = n0 - len(rows)
        return {"ok": True, "kind": "listed", "page": 1, "more": False, "rows": rows, "legit": legit, "hidden": hidden, "radar_updated": RADAR["updated"]}
    page = min(page, 10)
    if kind == "new":
        rows = pool_rows(cg.new_pools(page), seen)
    elif kind == "volume":
        rows = pool_rows(cg.pools_top("h24_volume_usd_desc", page), seen)
    elif kind == "gainers":
        rows = [r for r in pool_rows(cg.pools_gainers(page), seen) if r["ch24h"] is not None and r["ch24h"] < 100000]
    elif kind == "picks":
        order = {"BUY": 0, "WATCH": 1, "AVOID": 2}
        rows = [{"address": x["address"], "name": x["token"]["name"], "symbol": x["token"]["symbol"], "image": x["token"]["image"], "price": x["price"],
                 "ch1h": None, "ch24h": x["change24h"], "volume": None, "liquidity": x["liquidity"], "fdv": None, "age_h": x["age_h"]}
                for x in sorted(RADAR["items"], key=lambda x: (order.get(x["buy"]["call"], 3), -(x["buy"]["score"] or 0)))]
        kind = "picks"
    else:
        kind = "trending"
        rows = pool_rows(cg.trending_pools(page), seen)
    kc = known_calls()
    for r in rows:
        r["canise"] = kc.get(r["address"])
    n0 = len(rows)
    enrich([r for r in rows if not r.get("volume") or not r.get("fdv") or r.get("liquidity") is None])
    if legit:
        vet_unlisted(rows)
        rows = [r for r in rows if is_legit(r)]
    hidden = n0 - len(rows)
    more = kind in ("trending", "new", "volume", "gainers", "search") and len(rows) >= 5 and page < 10
    return {"ok": True, "kind": kind, "page": page, "more": more, "rows": rows, "legit": legit, "hidden": hidden, "radar_updated": RADAR["updated"]}


BORDER = {"BUY": 0, "WATCH": 1, "AVOID": 2}
ORDER = {"DIVERGENCE": 0, "EXITING": 1, "NEUTRAL": 2, "ACCUMULATING": 3, "UNKNOWN": 4}


def run_radar():
    if RADAR["running"]:
        return
    RADAR["running"] = True
    try:
        addrs = radar_candidates()
        with ThreadPoolExecutor(3) as ex:
            res = list(ex.map(lambda a: scan(a, ttl=60, deep=False), addrs))
        items = []
        for r in res:
            if r.get("ok"):
                save_snapshot(r)
                items.append(brief(r))
        items.sort(key=lambda x: (BORDER.get(x["buy"]["call"], 9), -(x["buy"]["score"] or 0)))
        RADAR.update(items=items, updated=int(time.time()), error=None)
        track_prices()
    except Exception as e:
        RADAR["error"] = str(e)
    finally:
        RADAR["running"] = False


def radar_loop():
    while True:
        run_radar()
        time.sleep(RADAR_EVERY)


_rate = {}


_scans = []
SCAN_BUDGET = int(os.environ.get("SCAN_BUDGET", "30"))  # fresh scans per minute for ALL visitors together (protects the CoinGecko credit budget)


def scan_budget_ok(addr):
    """Cached results are free; only a real new scan spends budget."""
    hit = _scan_cache.get(addr)
    if hit and hit[0] > time.time():
        return True
    now = time.time()
    _scans[:] = [t for t in _scans if t > now - 60]
    if len(_scans) >= SCAN_BUDGET:
        return False
    _scans.append(now)
    return True


def rate_ok(ip, limit=40, window=60):
    now = time.time()
    if len(_rate) > 2000:
        for k in [k for k, v in list(_rate.items()) if not v or v[-1] < now - window]:
            _rate.pop(k, None)
    q = [t for t in _rate.get(ip, []) if t > now - window]
    if len(q) >= limit:
        _rate[ip] = q
        return False
    q.append(now)
    _rate[ip] = q
    return True


CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; "
       "img-src 'self' data: https://coin-images.coingecko.com https://assets.geckoterminal.com https://assets.coingecko.com; "
       "frame-src https://www.geckoterminal.com; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")


class H(BaseHTTPRequestHandler):
    server_version = "canise"

    def log_message(self, *a):  # keep logs free of query strings
        pass

    def send(self, code, body, ctype="application/json; charset=utf-8"):
        if not isinstance(body, (bytes, bytearray)):
            body = json.dumps(body, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        if ctype.startswith("text/html"):
            self.send_header("Content-Security-Policy", CSP)
        self.send_header("Cache-Control", "no-store" if ctype.startswith("application/json") else "public, max-age=60")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path.startswith("/api/"):
            peer = self.client_address[0]
            ip = (self.headers.get("X-Real-IP") or peer).strip()[:64] if peer in ("127.0.0.1", "::1") else peer  # behind a local reverse proxy
            if not rate_ok(ip):
                return self.send(429, {"ok": False, "error": "Too many requests, slow down."})
            try:
                if u.path == "/api/token":
                    addr = (q.get("addr") or [""])[0].strip()
                    if not ADDR.match(addr):
                        return self.send(400, {"ok": False, "error": "Not a valid Solana token address."})
                    if not scan_budget_ok(addr):
                        return self.send(429, {"ok": False, "error": "Scan budget reached for this minute, try again shortly."})
                    r = scan(addr)
                    if r.get("ok"):
                        save_snapshot(r)
                    return self.send(200 if r.get("ok") else 404, r)
                if u.path == "/api/radar":
                    return self.send(200, {"ok": True, "updated": RADAR["updated"], "running": RADAR["running"], "error": RADAR["error"], "items": RADAR["items"]})
                if u.path == "/api/prices":
                    return self.send(200, {"ok": True, "ts": int(time.time()), "prices": live_prices(((q.get("addrs") or [""])[0]).split(","))})
                if u.path == "/api/live":
                    addr = (q.get("addr") or [""])[0].strip()
                    if not ADDR.match(addr):
                        return self.send(400, {"ok": False, "error": "bad address"})
                    return self.send(200, {"ok": True, "ts": int(time.time()), "live": live_prices([addr]).get(addr), "trades": recent_trades(addr)})
                if u.path == "/api/list":
                    return self.send(200, token_list((q.get("kind") or ["trending"])[0], _int((q.get("page") or ["1"])[0], 1), (q.get("q") or [""])[0].strip()[:60], (q.get("sort") or ["mcap"])[0], (q.get("legit") or ["0"])[0] == "1"))
                if u.path == "/api/ohlcv":
                    pool = (q.get("pool") or [""])[0].strip()
                    mint = (q.get("token") or [""])[0].strip()
                    tf = (q.get("tf") or ["1h"])[0]
                    spec = {"15m": ("minute", 15, 96), "1h": ("hour", 1, 168), "4h": ("hour", 4, 180), "1d": ("day", 1, 90)}.get(tf)
                    if not ADDR.match(pool) or not spec or (mint and not ADDR.match(mint)):
                        return self.send(400, {"ok": False, "error": "bad pool, token or timeframe"})
                    d = cg.pool_ohlcv(pool, spec[0], spec[1], spec[2], token=mint or None)
                    rows = (((d or {}).get("data") or {}).get("attributes") or {}).get("ohlcv_list") or []
                    candles = sorted(([int(r[0])] + [float(x) for x in r[1:6]] for r in rows if len(r) >= 6), key=lambda r: r[0])
                    return self.send(200, {"ok": True, "tf": tf, "candles": candles})
                if u.path == "/api/market":
                    sol, _ = cg.sol_context()
                    try:
                        meme = cg.category("solana-meme-coins")
                    except Exception:
                        meme = None
                    return self.send(200, {"ok": True, "sol": sol, "meme": meme, "catalog": len(CATALOG), "trending": solana_trending()})
                if u.path == "/api/benchmark":
                    return self.send(200, {"ok": True, **bench.report()})
                if u.path == "/api/status":
                    try:
                        credits = cg.key_info()
                    except Exception:
                        credits = None
                    return self.send(200, {"ok": True, "cg": cg.STATS, "credits": credits, "env": cg.ENV, "radar_updated": RADAR["updated"],
                                           "snapshots": db("SELECT COUNT(*) FROM snapshots")[0][0]})
            except cg.CGError as e:
                return self.send(502, {"ok": False, "error": str(e)})
            except Exception as e:
                return self.send(500, {"ok": False, "error": f"{type(e).__name__}: {e}"})
            return self.send(404, {"ok": False, "error": "unknown endpoint"})
        path = "index.html" if u.path in ("", "/") else u.path.lstrip("/")
        full = os.path.normpath(os.path.join(WEB, path))
        if os.path.commonpath([full, WEB]) != WEB or not os.path.isfile(full):
            return self.send(404, b"not found", "text/plain")
        with open(full, "rb") as fh:
            self.send(200, fh.read(), (mimetypes.guess_type(full)[0] or "application/octet-stream"))


if __name__ == "__main__":
    cg.key()  # fail early if the key is missing
    os.makedirs(WEB, exist_ok=True)
    threading.Thread(target=catalog_loop, daemon=True).start()
    threading.Thread(target=radar_loop, daemon=True).start()
    print(f"Canise on http://{HOST}:{PORT}  (CoinGecko env: {cg.ENV})")
    ThreadingHTTPServer((HOST, PORT), H).serve_forever()
