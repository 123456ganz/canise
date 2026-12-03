"""Canise - GMGN OpenAPI client (stdlib only): wallet forensics CoinGecko does not have.

bundler / sniper / insider / fresh-wallet / bot shares, smart-money and KOL holders, creator history, honeypot and tax.
* GMGN_API_KEY from .env, never sent to the browser. Optional: no key or any error = the layer is skipped.
* Free plan is rate limited (5 points burst), so calls are spaced and cached.
"""
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

import cg  # loads .env

HOST = "https://openapi.gmgn.ai"
_lock = threading.Lock()
_last = [0.0]
_ban = [0.0]
_cache = {}
STATS = {"calls": 0, "errors": 0, "last_error": None}
MIN_GAP = 0.45


def key():
    return os.environ.get("GMGN_API_KEY", "").strip()


def enabled():
    return bool(key())


def _call(path, query, ttl, weight=1):
    ck = path + json.dumps(query, sort_keys=True)
    hit = _cache.get(ck)
    if hit and hit[0] > time.time():
        return hit[1]
    if time.time() < _ban[0]:
        raise RuntimeError("rate limited, backing off")
    with _lock:  # one request at a time, spaced out (GMGN rejects bursts)
        wait = MIN_GAP * weight - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
    q = dict(query, timestamp=int(time.time()), client_id=str(uuid.uuid4()))
    req = urllib.request.Request(HOST + path + "?" + urllib.parse.urlencode(q),
                                 headers={"X-APIKEY": key(), "Accept": "application/json", "User-Agent": "canise/0.1"})
    STATS["calls"] += 1
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            j = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        STATS["errors"] += 1
        STATS["last_error"] = f"{path} HTTP {e.code}"
        if e.code == 429:
            _ban[0] = time.time() + 8
        raise RuntimeError(f"HTTP {e.code}")
    if j.get("code") != 0:
        STATS["errors"] += 1
        STATS["last_error"] = f"{path} {j.get('message')}"
        raise RuntimeError(str(j.get("message") or "error"))
    _cache[ck] = (time.time() + ttl, j.get("data"))
    return j.get("data")


def _f(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


def _p(x):  # ratio 0..1 -> percent
    v = _f(x)
    return None if v is None else round(v * 100, 2)


def analyze(mint, deep=True):
    """deep=False: info + security only (cheap, used for the radar). deep=True adds creator history and smart/KOL lists."""
    info = _call("/v1/token/info", {"chain": "sol", "address": mint}, 90)
    if not isinstance(info, dict) or not info:
        return None
    errors = {}
    try:
        sec = _call("/v1/token/security", {"chain": "sol", "address": mint}, 600)
    except Exception as e:
        sec, errors["security"] = None, str(e)
    st, ws, dv = info.get("stat") or {}, info.get("wallet_tags_stat") or {}, info.get("dev") or {}
    out = {"holder_count": info.get("holder_count"),
           "shares": {  # % of supply / of top traders, as GMGN defines them
               "bundler": _p(st.get("top_bundler_trader_percentage")), "sniper": _p(st.get("top70_sniper_hold_rate")),
               "insider": _p(st.get("top_rat_trader_percentage")), "fresh": _p(st.get("fresh_wallet_rate")),
               "bot": _p(st.get("bot_degen_rate")), "dev_team": _p(st.get("dev_team_hold_rate")),
               "creator": _p(st.get("creator_hold_rate")), "entrapment": _p(st.get("top_entrapment_trader_percentage")),
               "vault": _p(st.get("private_vault_hold_rate")), "top10": _p(st.get("top_10_holder_rate") or dv.get("top_10_holder_rate"))},
           "counts": {"smart": ws.get("smart_wallets") or 0, "kol": ws.get("renowned_wallets") or 0, "sniper": ws.get("sniper_wallets") or 0,
                      "bundler": ws.get("bundler_wallets") or 0, "insider": ws.get("rat_trader_wallets") or 0,
                      "fresh": ws.get("fresh_wallets") or 0, "whale": ws.get("whale_wallets") or 0, "bot": st.get("bot_degen_count") or 0},
           "creator_status": dv.get("creator_token_status"),
           "launchpad": info.get("launchpad_platform"), "ath_price": _f(info.get("ath_price")), "lp_locked_ratio": _p(info.get("locked_ratio")),
           "wash": info.get("is_wash_trading"), "rug_ratio": _f(info.get("rug_ratio")),
           "social": {"x_tokens": dv.get("twitter_create_token_count"), "x_deleted": dv.get("twitter_del_post_token_count"),
                      "cto": bool(dv.get("cto_flag"))},
           "errors": errors}
    if isinstance(sec, dict):
        lock = sec.get("lock_summary") or {}
        hp = sec.get("is_honeypot")
        out["security"] = {
            "honeypot": True if hp in (True, 1, "1") or sec.get("honeypot") == 1 else False if hp in (False, 0, "0") else None,
            "cannot_sell": bool(sec.get("can_not_sell")) if sec.get("can_not_sell") is not None else None,
            "buy_tax": _p(sec.get("buy_tax")), "sell_tax": _p(sec.get("sell_tax")),
            "blacklist": True if sec.get("is_blacklist") in (True, 1) or sec.get("blacklist") == 1 else None,
            "lp_burn": _p(sec.get("burn_ratio")), "lp_locked": _p(lock.get("lock_percent")), "flags": sec.get("flags") or []}
    out["smart"] = {"list": [], "smart_holding": 0, "kol_holding": 0}
    out["dev"] = None
    if not deep:
        return out
    creator = dv.get("creator_address")
    if creator:
        try:
            out["dev"] = _dev_profile(_call("/v1/user/created_tokens", {"chain": "sol", "wallet_address": creator}, 600) or {}, mint, creator)
        except Exception as e:
            errors["dev"] = str(e)
    lst = []
    for kind, tag in (("smart", "smart_degen"), ("kol", "renowned")):
        if not out["counts"][kind]:
            continue
        try:
            d = _call("/v1/market/token_top_holders", {"chain": "sol", "address": mint, "limit": 20, "tag": tag}, 300, weight=5) or {}
            for h in d.get("list") or []:
                pct = _p(h.get("amount_percentage"))
                lst.append({"address": h.get("address"), "kind": kind, "pct": pct, "usd": _f(h.get("usd_value")),
                            "profit": _f(h.get("profit")), "sold_pct": _p(h.get("sell_amount_percentage")),
                            "holding": bool(pct and pct > 0.0001), "realized": _f(h.get("realized_profit")), "buy_usd": _f(h.get("buy_volume_cur")), "last_active": h.get("last_active_timestamp"), "name": h.get("name") or h.get("twitter_name") or h.get("twitter_username"),
                            "x": h.get("twitter_username"), "wash": "wash_trader" in (h.get("tags") or []),
                            "bundler": "bundler" in (h.get("maker_token_tags") or [])})
        except Exception as e:
            errors["list_" + kind] = str(e)
    out["smart"]["list"] = lst
    for kind in ("smart", "kol"):
        out["smart"][kind + "_holding"] = sum(1 for x in lst if x["kind"] == kind and x["holding"])
        out["smart"][kind + "_usd"] = round(sum(x["usd"] or 0 for x in lst if x["kind"] == kind and x["holding"]), 2)
    return out


def _dev_profile(d, mint, creator):
    toks = d.get("tokens") or []
    inner, opened = int(d.get("inner_count") or 0), int(d.get("open_count") or 0)
    total = inner + opened
    now = time.time()
    prev = [t for t in toks if t.get("token_address") != mint and (now - (t.get("create_timestamp") or now)) > 3600]
    alive = [t for t in prev if (_f(t.get("market_cap")) or 0) >= 10000]
    flags = []
    mig = _p(d.get("open_ratio")) if total else None
    alive_pct = round(len(alive) / len(prev) * 100, 1) if prev else None
    if total >= 10 and (mig or 0) < 10:
        flags.append("low_migration")
    if len(prev) >= 5 and (alive_pct or 0) < 10:
        flags.append("low_survival")
    if total >= 50:
        flags.append("factory")
    risk = "high" if ("factory" in flags and flags != ["factory"]) or len(flags) >= 2 else "med" if flags else "low" if total else "new"
    ath = d.get("creator_ath_info") or {}
    return {"address": creator, "created": total, "migrated": opened, "migrated_pct": mig, "alive": len(alive), "alive_pct": alive_pct,
            "sampled": len(prev), "best_ath_usd": _f(ath.get("ath_mc")), "best_ath_symbol": ath.get("token_symbol"), "flags": flags, "risk": risk,
            "recent": [{"mint": t.get("token_address"), "symbol": t.get("symbol"), "mcap": _f(t.get("market_cap")),
                        "ath": _f(t.get("token_ath_mc")), "migrated": bool(t.get("is_open")), "ts": t.get("create_timestamp")}
                       for t in sorted(toks, key=lambda t: -(t.get("create_timestamp") or 0))[:6]]}
