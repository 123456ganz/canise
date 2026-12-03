"""Canise analysis engine.

Turns CoinGecko onchain data for one Solana token into:
  * 4 pillars (security, holders, market, smart money), each 0-100 with a confidence
  * an overall verdict (OK / CAUTION / AVOID) with plus/minus reasons
  * the headline "exit-liquidity" signal: are the most profitable wallets selling
    while new holders are still arriving?

Every number comes from CoinGecko API endpoints (listed per signal in `src`).
All scores, labels and thresholds are Canise's own computation, not CoinGecko fields.
"""
import datetime as dt
import re
import time
from concurrent.futures import ThreadPoolExecutor

import cg
import gmgn
import helius

BOT_TX = 500  # a "top trader" with this many buys+sells is treated as an automated wallet (our heuristic)

PILLARS = {
    "security": {"id": "Keamanan", "en": "Security", "w": 0.25, "expect": 7.0},
    "holders": {"id": "Holder", "en": "Holders", "w": 0.25, "expect": 8.0},
    "market": {"id": "Market", "en": "Market", "w": 0.20, "expect": 9.5},
    "smart": {"id": "Uang pintar", "en": "Smart money", "w": 0.30, "expect": 6.5},
}


FOOTPRINT = {}   # wallet -> set of token addresses where it is a top trader (since the server started)
MM_TOKENS = 3


def f(x):
    try:
        if x is None or x == "":
            return None
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


def ts(s):
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def T(id_, en):
    return {"id": id_, "en": en}


def _scrub(msg):
    """Error text goes to the browser: make sure no API key can ever be part of it."""
    msg = str(msg)
    for k in (cg.os.environ.get("HELIUS_API_KEY", ""), cg.os.environ.get("GMGN_API_KEY", ""), cg.os.environ.get("COINGECKO_API_KEY", "")):
        if k:
            msg = msg.replace(k, "***")
    return msg[:200]


def step(x, table):
    """table: [(min, value), ...] descending by min; last row is the fallback."""
    for lim, v in table:
        if x >= lim:
            return v
    return table[-1][1]


_HANDLE = re.compile(r"^[A-Za-z0-9_]{1,32}$")


def clean_links(info, addr, pool):
    """Only well-formed https links / plain handles are returned, never raw strings from token creators."""
    out = {}
    for w in info.get("websites") or []:
        if isinstance(w, str) and re.match(r"^https://[^\s<>\"']{4,200}$", w):
            out["website"] = w
            break
    tw = (info.get("twitter_handle") or "").split("/")[0].lstrip("@")
    if _HANDLE.match(tw):
        out["x"] = f"https://x.com/{tw}"
    tg = (info.get("telegram_handle") or "").split("/")[0].lstrip("@")
    if _HANDLE.match(tg):
        out["telegram"] = f"https://t.me/{tg}"
    d = info.get("discord_url")
    if isinstance(d, str) and re.match(r"^https://(discord\.gg|discord\.com)/[A-Za-z0-9_/-]{2,60}$", d):
        out["discord"] = d
    cid = info.get("coingecko_coin_id")
    if isinstance(cid, str) and re.match(r"^[a-z0-9-]{1,80}$", cid):
        out["coingecko"] = f"https://www.coingecko.com/en/coins/{cid}"
    if pool and re.match(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$", pool):
        out["geckoterminal"] = f"https://www.geckoterminal.com/solana/pools/{pool}"
    out["solscan"] = f"https://solscan.io/token/{addr}"
    return out


def money(v):
    if v is None:
        return "-"
    a = abs(v)
    for d, u in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if a >= d * 0.9995:
            return f"{'-' if v < 0 else ''}${a / d:.1f}{u}"
    return f"{'-' if v < 0 else ''}${a:,.0f}"


def _fetch(addr, deep=True):
    jobs = {
        "info": cg.token_info,
        "data": cg.token_data,
        "holders": cg.top_holders,
        "chart": cg.holders_chart,
        "traders": cg.top_traders,
        "trades": cg.trades,
    }
    if gmgn.enabled():
        jobs["gmgn"] = lambda a: gmgn.analyze(a, deep)
    out, errs = {}, {}
    with ThreadPoolExecutor(7) as ex:
        futs = {k: ex.submit(fn, addr) for k, fn in jobs.items()}
        for k, fu in futs.items():
            try:
                out[k] = fu.result()
            except Exception as e:  # one failed source lowers confidence, it does not fail the scan
                out[k], errs[k] = None, str(e)
    return out, errs


def analyze(addr, deep=True):
    t0 = time.time()
    calls0 = cg.STATS["calls"]
    R, errs = _fetch(addr, deep)
    S, B = [], []  # signals, blockers
    now = time.time()

    def sig(p, id_, v, w, text, src):
        if v is None or not w:
            return
        S.append({"p": p, "id": id_, "v": round(max(0, min(100, v))), "w": w, "text": text, "src": src})

    # ---------------- token basics ----------------
    info = ((R["info"] or {}).get("data") or {}).get("attributes") or {}
    data = ((R["data"] or {}).get("data") or {}).get("attributes") or {}
    pools = [p["attributes"] for p in ((R["data"] or {}).get("included") or []) if p.get("type") == "pool"]
    if not info and not data:
        return {"ok": False, "error": "Token not found on CoinGecko onchain data (Solana).", "address": addr}

    # token-level total_reserve_in_usd counts only the token side (audit: ~half of what GeckoTerminal/DexScreener show);
    # pool reserve_in_usd matches both, so use the sum over the returned top pools
    pool_liq = sum(f(p.get("reserve_in_usd")) or 0 for p in pools)
    liq = pool_liq if pool_liq > 0 else f(data.get("total_reserve_in_usd"))
    fdv = f(data.get("fdv_usd"))
    mcap = f(data.get("market_cap_usd"))
    vol24 = f((data.get("volume_usd") or {}).get("h24"))
    price = f(data.get("price_usd"))
    coin = None
    if info.get("coingecko_coin_id"):
        try:
            cj = cg.coin(info["coingecko_coin_id"]) or {}
            md = cj.get("market_data") or {}
            coin = {"id": cj.get("id"), "rank": cj.get("market_cap_rank"), "ath": (md.get("ath") or {}).get("usd"),
                    "ath_pct": (md.get("ath_change_percentage") or {}).get("usd"), "atl": (md.get("atl") or {}).get("usd"),
                    "circ": md.get("circulating_supply"), "total": md.get("total_supply"), "max": md.get("max_supply"),
                    "cg_mcap": (md.get("market_cap") or {}).get("usd"), "cg_fdv": (md.get("fully_diluted_valuation") or {}).get("usd"),
                    "ch7d": md.get("price_change_percentage_7d"), "ch30d": md.get("price_change_percentage_30d"),
                    "ch1h": (md.get("price_change_percentage_1h_in_currency") or {}).get("usd"),
                    "watchlist": cj.get("watchlist_portfolio_users"), "genesis": cj.get("genesis_date")}
            try:
                pr = [x[1] for x in cg.market_chart(info["coingecko_coin_id"], 30) if len(x) > 1 and x[1]]
                if len(pr) >= 24:
                    hi, lo, last = max(pr), min(pr), pr[-1]
                    coin["range30"] = {"hi": hi, "lo": lo, "from_hi_pct": (last / hi - 1) * 100, "from_lo_pct": (last / lo - 1) * 100,
                                       "pos_pct": (last - lo) / (hi - lo) * 100 if hi > lo else None, "spark": pr[::max(1, len(pr) // 60)][-60:]}
            except Exception:
                pass
        except Exception:
            coin = None
    # tokenomics: CoinGecko supply data first, onchain token data as fallback
    tk = {"source": None}
    try:
        c_ = coin or {}
        circ, total_s, max_s = f(c_.get("circ")), f(c_.get("total")), f(c_.get("max"))
        t_mcap, t_fdv = f(c_.get("cg_mcap")) or mcap, f(c_.get("cg_fdv")) or fdv
        if not total_s and price and t_fdv:
            total_s = t_fdv / price
        denom = max_s or total_s
        tk = {"source": "CoinGecko coin" if coin else "CoinGecko onchain", "circ": circ, "total": total_s, "max": max_s,
              "mcap": t_mcap, "fdv": t_fdv,
              "circ_pct": (circ / denom * 100) if circ and denom else None,
              "fdv_mcap": (t_fdv / t_mcap) if t_fdv and t_mcap else None,
              "locked_pct": ((1 - circ / denom) * 100) if circ and denom and circ <= denom else None,
              "ath_pct": f(c_.get("ath_pct")), "rank": c_.get("rank")}
        if not any(tk.get(k) for k in ("circ", "total", "fdv")):
            tk["source"] = None
    except Exception:
        tk = {"source": None}
    buys = sum((p.get("transactions") or {}).get("h24", {}).get("buys", 0) or 0 for p in pools)
    sells = sum((p.get("transactions") or {}).get("h24", {}).get("sells", 0) or 0 for p in pools)
    created = [ts(p.get("pool_created_at")) for p in pools if ts(p.get("pool_created_at"))]
    age_h = (now - min(created)) / 3600 if created else None
    main = max(pools, key=lambda p: f(p.get("reserve_in_usd")) or 0) if pools else {}
    chg24 = f((main.get("price_change_percentage") or {}).get("h24"))

    # ---------------- security ----------------
    def auth(v):  # CoinGecko returns "no" when revoked
        return None if v is None else (str(v).strip().lower() not in ("no", "none", "null", "", "false", "0"))

    mint, freeze = auth(info.get("mint_authority")), auth(info.get("freeze_authority"))
    chain = None  # independent onchain read via Helius (optional)
    if helius.enabled():
        try:
            with ThreadPoolExecutor(2) as ex_:
                fm = ex_.submit(helius.mint_info, addr)
                mi_ = fm.result()
                dv_ = info.get("developer_address")
                dev_ = None
                if dv_:
                    try:
                        dev_ = ex_.submit(helius.dev_activity, dv_, addr, mi_["supply"], mi_["decimals"]).result()
                    except Exception:
                        dev_ = None
            on_mint, on_freeze = mi_["mint_authority"] is not None, mi_["freeze_authority"] is not None
            chain = {"program": mi_["program"], "mint_authority": on_mint, "freeze_authority": on_freeze, "extensions": mi_["extensions"],
                     "risky": mi_["risky"], "transfer_fee_pct": mi_["transfer_fee_pct"], "dev": dev_,
                     "agrees": (mint is None or mint == on_mint) and (freeze is None or freeze == on_freeze)}
            mint, freeze = on_mint, on_freeze  # the chain is the ground truth
        except Exception as e_:
            errs["helius"] = str(e_)
    established = bool(coin and coin.get("rank") and coin["rank"] <= 300)  # ranked CoinGecko assets (stablecoins, liquid staking): issuer-held authority is by design
    if mint is not None:
        if mint and established:
            sig("security", "mint", 40, 2.5, T("Mint authority aktif, tetapi aset ini peringkat CoinGecko teratas (dikelola penerbit)", "Mint authority active, but a top-ranked CoinGecko asset (issuer-managed)"), "token info")
        elif mint:
            sig("security", "mint", 0, 4, T("Mint authority masih aktif: supply bisa dicetak ulang", "Mint authority still active: supply can be minted again"), "token info")
            B.append(T("Mint authority aktif", "Mint authority is active"))
        else:
            sig("security", "mint", 100, 2.5, T("Mint authority sudah dicabut", "Mint authority revoked"), "token info")
    if freeze is not None:
        if freeze and established:
            sig("security", "freeze", 40, 2, T("Freeze authority aktif, tetapi aset ini peringkat CoinGecko teratas (dikelola penerbit)", "Freeze authority active, but a top-ranked CoinGecko asset (issuer-managed)"), "token info")
        elif freeze:
            sig("security", "freeze", 0, 4, T("Freeze authority aktif: dompet bisa dibekukan", "Freeze authority active: wallets can be frozen"), "token info")
            B.append(T("Freeze authority aktif", "Freeze authority is active"))
        else:
            sig("security", "freeze", 100, 2, T("Freeze authority sudah dicabut", "Freeze authority revoked"), "token info")
    if chain:
        for x in chain["risky"]:
            sig("security", "ext", 0, 4, T("Ekstensi Token-2022 berisiko: " + x, "Risky Token-2022 extension: " + x), "onchain (Helius)")
            B.append(T("Ekstensi token berisiko", "Risky token extension"))
        tf = chain["transfer_fee_pct"]
        if tf:
            sig("security", "fee", 0 if tf > 5 else 40, 3, T(f"Setiap transfer dipotong {tf:.1f}%", f"Every transfer is taxed {tf:.1f}%"), "onchain (Helius)")
        d_ = chain["dev"]
        if d_ and d_.get("sent_out_pct") is not None:
            so, bp = d_["sent_out_pct"], d_.get("balance_pct") or 0
            if so >= 20 and bp < 1:
                sig("holders", "dev", 10, 2.5, T(f"Pembuat sudah mengirim keluar {so:.0f}% supply dan kini memegang {bp:.1f}%", f"Creator has sent out {so:.0f}% of supply and now holds {bp:.1f}%"), "onchain (Helius)")
            elif so >= 5 and bp < 1:
                sig("holders", "dev", 35, 2, T(f"Pembuat sudah menjual/mengirim {so:.0f}% supply dan kini memegang {bp:.1f}%", f"Creator moved {so:.0f}% of supply out and now holds {bp:.1f}%"), "onchain (Helius)")
            elif bp >= 1:
                sig("holders", "dev", 55 if bp < 10 else 30, 1.5, T(f"Pembuat masih memegang {bp:.1f}% supply", f"Creator still holds {bp:.1f}% of supply"), "onchain (Helius)")
    gm = R.get("gmgn")  # GMGN wallet forensics (optional)
    if gm:
        sc = gm.get("security") or {}
        if sc.get("honeypot") or sc.get("cannot_sell"):
            sig("security", "honey", 0, 5, T("Token tidak bisa dijual (honeypot)", "Token cannot be sold (honeypot)"), "GMGN")
            B.append(T("Honeypot: tidak bisa dijual", "Honeypot: cannot be sold"))
        stx = sc.get("sell_tax")
        if stx is not None and stx > 0:
            if stx > 10:
                B.append(T(f"Pajak jual {stx:.0f}%", f"{stx:.0f}% sell tax"))
            sig("security", "tax", 0 if stx > 10 else 45 if stx > 3 else 80, 2, T(f"Pajak jual {stx:.1f}%", f"Sell tax {stx:.1f}%"), "GMGN")
        lpb, lpl = sc.get("lp_burn"), sc.get("lp_locked")
        if lpb is not None or lpl is not None:
            safe_lp = max(lpb or 0, lpl or 0)
            sig("security", "lp", step(safe_lp, [(90, 100), (50, 70), (10, 40), (0, 15)]), 2.5,
                T(f"{safe_lp:.0f}% likuiditas dibakar/dikunci: sulit di-rug", f"{safe_lp:.0f}% of liquidity burned/locked: hard to rug") if safe_lp >= 50 else
                T("Likuiditas tidak dikunci: pembuat bisa menarik", "Liquidity not locked: creator can pull it"), "GMGN")
        if sc.get("blacklist"):
            sig("security", "blk", 10, 2, T("Token punya blacklist: dompet bisa diblokir", "Token has a blacklist: wallets can be blocked"), "GMGN")
        sh = gm.get("shares") or {}
        if sh.get("bundler") is not None:
            b_ = sh["bundler"]
            sig("holders", "bundler", step(100 - b_, [(95, 100), (85, 80), (75, 55), (60, 30), (0, 10)]), 2.5,
                T(f"Bundler memegang/menguasai {b_:.0f}% (dibeli terkoordinasi saat peluncuran)", f"Bundlers account for {b_:.0f}% (coordinated launch buys)"), "GMGN")
        if sh.get("sniper") is not None and sh["sniper"] > 0:
            sig("holders", "sniper", step(100 - sh["sniper"], [(95, 90), (85, 60), (70, 30), (0, 10)]), 1.5,
                T(f"Sniper memegang {sh['sniper']:.1f}%", f"Snipers hold {sh['sniper']:.1f}%"), "GMGN")
        if sh.get("insider") is not None and sh["insider"] > 0:
            sig("holders", "insider", step(100 - sh["insider"], [(95, 90), (85, 55), (70, 25), (0, 8)]), 2,
                T(f"Insider/rat trader {sh['insider']:.0f}%", f"Insider (rat) traders {sh['insider']:.0f}%"), "GMGN")
        if sh.get("fresh") is not None:
            sig("holders", "fresh", step(100 - sh["fresh"], [(90, 85), (75, 55), (50, 30), (0, 10)]), 1,
                T(f"{sh['fresh']:.0f}% dompet baru (fresh)", f"{sh['fresh']:.0f}% fresh wallets"), "GMGN")
        if sh.get("dev_team") is not None and sh["dev_team"] > 0:
            sig("holders", "devteam", step(100 - sh["dev_team"], [(98, 85), (90, 55), (75, 25), (0, 8)]), 1.5,
                T(f"Tim dev memegang {sh['dev_team']:.1f}%", f"Dev team holds {sh['dev_team']:.1f}%"), "GMGN")
        dv_ = gm.get("dev")
        if dv_ and dv_.get("created"):
            rk = dv_["risk"]
            sig("holders", "devrep", 12 if rk == "high" else 40 if rk == "med" else 85, 2.5,
                T(f"Pembuat sudah membuat {dv_['created']} token, {dv_['migrated_pct'] or 0:.0f}% lulus, {dv_['alive_pct'] or 0:.0f}% masih hidup",
                  f"Creator launched {dv_['created']} tokens, {dv_['migrated_pct'] or 0:.0f}% graduated, {dv_['alive_pct'] or 0:.0f}% still alive"), "GMGN")
        sm = gm.get("smart") or {}
        listed = [x for x in (sm.get("list") or [])]
        if listed:
            hold = sum(1 for x in listed if x["holding"])
            sig("smart", "gm_hold", step(hold / len(listed) * 100, [(60, 90), (35, 70), (15, 50), (0, 25)]), 2.5,
                T(f"{hold} dari {len(listed)} smart wallet/KOL yang pernah membeli masih memegang",
                  f"{hold} of {len(listed)} smart wallets/KOLs that bought still hold"), "GMGN")
    gt = f(info.get("gt_score"))
    if gt is not None:
        sig("security", "gt", gt, 3, T(f"GT Score {gt:.0f}/100 (skor kualitas GeckoTerminal)", f"GT Score {gt:.0f}/100 (GeckoTerminal quality score)"), "token info")

    # ---------------- holders ----------------
    dist = (info.get("holders") or {}).get("distribution_percentage") or {}
    hcount = f((info.get("holders") or {}).get("count"))
    top10 = f(dist.get("top_10"))
    hl = (((R["holders"] or {}).get("data") or {}).get("attributes") or {}).get("holders") or []
    if top10 is not None:
        v = step(100 - top10, [(85, 100), (75, 80), (65, 60), (50, 35), (30, 15), (0, 0)])
        sig("holders", "top10", v, 3, T(f"10 holder teratas memegang {top10:.1f}%", f"Top 10 holders own {top10:.1f}%"), "token info")
    if hl:
        top1 = f(hl[0].get("percentage"))
        if top1 is not None:
            sig("holders", "top1", step(100 - top1, [(95, 95), (90, 75), (80, 45), (0, 15)]), 1.5,
                T(f"Holder terbesar memegang {top1:.1f}% (bisa saja pool/program)", f"Largest holder owns {top1:.1f}% (may be a pool/program)"), "top holders")
    if hcount is not None:
        sig("holders", "count", step(hcount, [(10000, 100), (2000, 80), (500, 60), (100, 35), (0, 15)]), 1.5,
            T(f"{hcount:,.0f} holder", f"{hcount:,.0f} holders"), "token info")

    pts = [(ts(a), b) for a, b in ((((R["chart"] or {}).get("data") or {}).get("attributes") or {}).get("token_holders_list") or []) if ts(a)]
    h24 = h7 = None
    if len(pts) >= 3:
        last_t, last_c = pts[-1]
        ref = [c for t_, c in pts if t_ <= last_t - 86400]
        if ref and ref[-1]:
            h24 = (last_c - ref[-1]) / ref[-1] * 100
        if pts[0][1]:
            h7 = (last_c - pts[0][1]) / pts[0][1] * 100
    if h24 is not None:
        sig("holders", "trend", step(h24, [(5, 85), (0.2, 70), (-1, 55), (-5, 35), (-100, 10)]), 1.5,
            T(f"Jumlah holder {h24:+.1f}% dalam 24 jam", f"Holder count {h24:+.1f}% over 24h"), "holders chart")

    # ---------------- market ----------------
    if liq is not None:
        sig("market", "liq", step(liq, [(1e6, 100), (2.5e5, 85), (5e4, 65), (1e4, 40), (2e3, 20), (0, 5)]), 3,
            T(f"Likuiditas {money(liq)}", f"Liquidity {money(liq)}"), "token data")
        if liq < 2000:
            B.append(T("Likuiditas hampir nol", "Almost no liquidity"))
    if liq and fdv:
        r = liq / fdv * 100
        sig("market", "liqfdv", step(r, [(5, 90), (2, 70), (0.5, 45), (0, 20)]), 1.5,
            T(f"Likuiditas = {r:.1f}% dari FDV", f"Liquidity = {r:.1f}% of FDV"), "token data")
    if tk.get("circ_pct") is not None:
        cp = tk["circ_pct"]
        sig("market", "unlock", step(cp, [(90, 90), (70, 75), (50, 55), (25, 35), (0, 15)]), 1.5,
            T("Seluruh suplai sudah beredar: tidak ada unlock tersisa", "All supply already circulating: no unlock overhang") if cp >= 99 else
            T(f"{cp:.0f}% suplai beredar ({100 - cp:.0f}% belum beredar: potensi tekanan jual saat dibuka)",
              f"{cp:.0f}% of supply circulating ({100 - cp:.0f}% not yet: sell pressure when unlocked)"), "CoinGecko")
    elif tk.get("fdv_mcap"):
        fm = tk["fdv_mcap"]
        sig("market", "unlock", step(-fm, [(-1.1, 90), (-2, 65), (-4, 40), (-1e9, 15)]), 1.2,
            T(f"FDV {fm:.1f}x mkt cap", f"FDV is {fm:.1f}x market cap"), "CoinGecko")
    if liq and vol24 is not None:
        turn = vol24 / liq
        v = 85 if 0.3 <= turn <= 10 else 50 if turn <= 40 and turn > 10 else 20 if turn > 40 else 35
        sig("market", "turn", v, 1.5, T(f"Volume 24j = {turn:.1f}x likuiditas", f"24h volume = {turn:.1f}x liquidity"), "token data")
    if buys + sells >= 20:
        br = buys / (buys + sells)
        sig("market", "bs", 35 if br < 0.4 else 70, 1, T(f"{br * 100:.0f}% transaksi 24j adalah beli", f"{br * 100:.0f}% of 24h transactions are buys"), "pools")
    if chg24 is not None:
        v = 35 if chg24 > 300 else step(chg24, [(-10, 70), (-30, 45), (-1000, 15)])
        sig("market", "chg", v, 1.5, T(f"Harga {chg24:+.1f}% dalam 24 jam", f"Price {chg24:+.1f}% over 24h"), "pools")
    if age_h is not None:
        sig("market", "age", step(age_h, [(168, 85), (24, 70), (6, 55), (1, 40), (0, 20)]), 1, T(f"Umur pool tertua {age_h:.0f} jam", f"Oldest pool is {age_h:.0f}h old"), "pools")

    # ---------------- smart money (top traders x recent trades) ----------------
    traders = (((R["traders"] or {}).get("data") or {}).get("attributes") or {}).get("traders") or []
    # cross-token footprint: a wallet that is a top trader in 3+ different tokens is almost always a market maker, not "smart money"
    traders = [t for t in traders if isinstance(t, dict) and t.get("address")]
    if len(FOOTPRINT) > 50000:
        FOOTPRINT.clear()
    for t in traders:
        FOOTPRINT.setdefault(t["address"], set()).add(addr)
    rows = []
    for t in traders:
        n = (t.get("total_buy_count") or 0) + (t.get("total_sell_count") or 0)
        rows.append({
            "address": t["address"], "pnl": f(t.get("realized_pnl_usd")) or 0.0,
            "buys": t.get("total_buy_count") or 0, "sells": t.get("total_sell_count") or 0,
            "buy_usd": f(t.get("total_buy_usd")) or 0.0, "sell_usd": f(t.get("total_sell_usd")) or 0.0,
            "bot": n >= BOT_TX or len(FOOTPRINT.get(t["address"], ())) >= MM_TOKENS,
            "mm": len(FOOTPRINT.get(t["address"], ())) >= MM_TOKENS, "tokens": len(FOOTPRINT.get(t["address"], ())),
        })
    winners = [r for r in rows if r["pnl"] > 0]
    wset = {r["address"]: r for r in winners}
    profit = sum(r["pnl"] for r in winners)
    bot_profit = sum(r["pnl"] for r in winners if r["bot"])
    top3 = sum(sorted((r["pnl"] for r in winners), reverse=True)[:3])
    smart = {"traders": len(rows), "winners": len(winners), "profit_usd": profit, "bot_profit_pct": None, "top3_pct": None}
    if profit > 0:
        smart["bot_profit_pct"] = bot_profit / profit * 100
        smart["top3_pct"] = top3 / profit * 100
        sig("smart", "conc", step(100 - smart["top3_pct"], [(60, 80), (35, 60), (15, 40), (0, 25)]), 1,
            T(f"3 trader teratas menguasai {smart['top3_pct']:.0f}% dari total profit", f"Top 3 traders hold {smart['top3_pct']:.0f}% of all profit"), "top traders")
        sig("smart", "bots", step(100 - smart["bot_profit_pct"], [(60, 75), (30, 55), (0, 40)]), 1.5,
            T(f"{smart['bot_profit_pct']:.0f}% profit diambil wallet otomatis (bot)", f"{smart['bot_profit_pct']:.0f}% of profit is captured by automated wallets (bots)"), "top traders")

    # recent flow of the winners' cohort, from the last trades sample
    tr = [x["attributes"] for x in ((R["trades"] or {}).get("data") or [])]
    flow = {"sample_trades": len(tr), "winner_trades": 0, "winner_net_usd": 0.0, "winner_buy_usd": 0.0, "winner_sell_usd": 0.0,
            "net_pct": None, "window_min": None}
    if tr:
        times = [ts(x.get("block_timestamp")) for x in tr if ts(x.get("block_timestamp"))]
        if times:
            flow["window_min"] = round((max(times) - min(times)) / 60, 1)
        tot = 0.0
        for x in tr:
            usd = f(x.get("volume_in_usd")) or 0.0
            tot += usd
            if x.get("tx_from_address") in wset:
                flow["winner_trades"] += 1
                if x.get("kind") == "buy":
                    flow["winner_buy_usd"] += usd
                elif x.get("kind") == "sell":
                    flow["winner_sell_usd"] += usd
        flow["winner_net_usd"] = flow["winner_buy_usd"] - flow["winner_sell_usd"]
        if tot > 0:
            flow["net_pct"] = flow["winner_net_usd"] / tot * 100
    if flow["net_pct"] is not None and flow["winner_trades"] >= 5:
        n = flow["net_pct"]
        sig("smart", "flow", step(n, [(10, 95), (3, 80), (-3, 60), (-10, 35), (-100, 8)]), 4,
            T(f"Trader paling untung: net {money(flow['winner_net_usd'])} dalam {flow['window_min']} menit terakhir ({n:+.1f}% volume)",
              f"Most profitable traders: net {money(flow['winner_net_usd'])} over the last {flow['window_min']} min ({n:+.1f}% of volume)"), "top traders + trades")

    # ---------------- headline: exit-liquidity signal ----------------
    exit_sig = {"state": "UNKNOWN", "text": T("Data belum cukup", "Not enough data")}
    n = flow["net_pct"]
    if n is not None and flow["winner_trades"] >= 8:
        rising = h24 is not None and h24 > 0.2
        if n <= -5 and rising:
            exit_sig = {"state": "DIVERGENCE", "text": T("Pemain besar keluar, holder baru masuk: pola korban (exit liquidity)", "Winners are selling while new holders keep arriving: exit-liquidity pattern")}
        elif n <= -5:
            exit_sig = {"state": "EXITING", "text": T("Trader paling untung sedang menjual", "The most profitable traders are net sellers")}
        elif n >= 5:
            exit_sig = {"state": "ACCUMULATING", "text": T("Trader paling untung sedang mengakumulasi", "The most profitable traders are net buyers")}
        else:
            exit_sig = {"state": "NEUTRAL", "text": T("Tidak ada aliran yang jelas dari trader paling untung", "No clear flow from the most profitable traders")}
    exit_sig.update({"holders_24h_pct": h24, "holders_7d_pct": h7, "winner_net_pct": n})

    # ---------------- aggregate ----------------
    EXTRA_SRC = ("GMGN", "onchain (Helius)")  # extra evidence: may lower a call, never raise one

    def aggregate(sigs):
        pl = {}
        for pid, meta in PILLARS.items():
            ss = [x for x in sigs if x["p"] == pid]
            sw = sum(x["w"] for x in ss)
            pl[pid] = {"name": {"id": meta["id"], "en": meta["en"]},
                       "score": round(sum(x["v"] * x["w"] for x in ss) / sw) if sw else None,
                       "confidence": round(min(1.0, sw / meta["expect"]) * 100)}
        num_ = den_ = 0.0
        for pid, meta in PILLARS.items():
            p_ = pl[pid]
            if p_["score"] is None:
                continue
            wt = meta["w"] * p_["confidence"] / 100
            num_ += p_["score"] * wt
            den_ += wt
        return pl, (round(num_ / den_) if den_ else None), round(sum(pl[p]["confidence"] * PILLARS[p]["w"] for p in PILLARS))

    pil, total_all, conf = aggregate(S)
    _, total_core, _ = aggregate([x for x in S if x["src"] not in EXTRA_SRC])
    if total_core is None:
        total = total_all
    elif total_all is None:
        total = total_core
    else:
        total = min(total_core, total_all)  # CoinGecko-derived score is the ceiling
    if total is None:
        level = "unknown"
    elif B or total < 40:
        level = "bad"
    elif total < 65:
        level = "warn"
    else:
        level = "ok"
    if exit_sig["state"] == "DIVERGENCE" and level == "ok":
        level = "warn"
    reasons = []
    for s in sorted(S, key=lambda s: -s["w"] * abs(s["v"] - 55)):
        if s["v"] >= 70 or s["v"] <= 35:
            reasons.append({"kind": "plus" if s["v"] >= 70 else "minus", "text": s["text"], "src": s["src"]})
    verdict = {"level": level, "score": total, "core_score": total_core, "extra_effect": (total - total_core) if (total is not None and total_core is not None) else None,
               "confidence": conf, "blockers": B, "reasons": reasons[:8]}

    # ---------------- "worth buying today?" call ----------------
    why, risks = [], []
    if exit_sig["state"] == "ACCUMULATING":
        why.append(T("Trader paling untung sedang membeli", "The most profitable traders are net buyers"))
    elif exit_sig["state"] == "NEUTRAL":
        why.append(T("Trader paling untung tidak sedang keluar", "The most profitable traders are not leaving"))
    if h24 is not None and h24 > 0.2:
        why.append(T(f"Holder naik {h24:+.1f}% dalam 24 jam", f"Holders up {h24:+.1f}% in 24h"))
    if total is not None and total >= 65:
        why.append(T(f"Skor keseluruhan {total}/100", f"Overall score {total}/100"))
    if liq and liq >= 25000:
        why.append(T(f"Likuiditas {money(liq)}: cukup untuk keluar", f"Liquidity {money(liq)}: enough to exit"))
    if B:
        risks += [b["text"] if isinstance(b, dict) and "text" in b else b for b in B]
    if exit_sig["state"] in ("DIVERGENCE", "EXITING"):
        risks.append(exit_sig["text"])
    if total is None or total < 65:
        risks.append(T("Skor keseluruhan di bawah 65", "Overall score below 65"))
    if not liq or liq < 25000:
        risks.append(T("Likuiditas di bawah $25 rb: susah keluar", "Liquidity under $25k: hard to exit"))
    if age_h is not None and age_h < 6:
        risks.append(T("Token berumur kurang dari 6 jam", "Token is less than 6 hours old"))
    if chg24 is not None and chg24 > 150:
        risks.append(T(f"Sudah naik {chg24:.0f}% dalam 24 jam: rawan koreksi", f"Already up {chg24:.0f}% in 24h: pullback risk"))
    if chg24 is not None and chg24 < -50:
        risks.append(T(f"Sudah turun {abs(chg24):.0f}% dalam 24 jam: tren jatuh", f"Already down {abs(chg24):.0f}% in 24h: falling trend"))
    d_ = (chain or {}).get("dev") or {}
    if d_.get("sent_out_pct", 0) >= 20 and (d_.get("balance_pct") or 0) < 1:
        risks.append(T("Pembuat sudah keluar dari token ini", "Creator has already exited this token"))
    if chain and chain.get("transfer_fee_pct"):
        risks.append(T(f"Pajak transfer {chain['transfer_fee_pct']:.1f}%", f"{chain['transfer_fee_pct']:.1f}% transfer tax"))
    if gm:
        sh_ = gm.get("shares") or {}
        if (sh_.get("bundler") or 0) >= 35:
            risks.append(T(f"Bundler menguasai {sh_['bundler']:.0f}%", f"Bundlers control {sh_['bundler']:.0f}%"))
        if (gm.get("dev") or {}).get("risk") == "high":
            risks.append(T("Pembuat adalah pabrik token (hampir semua mati)", "Creator is a token factory (nearly all die)"))
    if tk.get("circ_pct") is not None and tk["circ_pct"] < 30:
        risks.append(T(f"Hanya {tk['circ_pct']:.0f}% suplai beredar: risiko unlock", f"Only {tk['circ_pct']:.0f}% of supply circulating: unlock risk"))
    if conf < 50:
        risks.append(T("Data belum cukup yakin", "Data confidence is low"))
    hard = bool(B) or exit_sig["state"] in ("DIVERGENCE", "EXITING") or (total is not None and total < 40)
    if hard:
        call = "AVOID"
    elif not risks and total is not None:
        call = "BUY"
    else:
        call = "WATCH"
    bscore = None
    if total is not None:
        bscore = total + (10 if exit_sig["state"] == "ACCUMULATING" else 0) + (5 if h24 is not None and h24 > 0.2 else 0) - 5 * len(risks)
        bscore = max(0, min(100, bscore))
    buy = {"call": call, "score": bscore, "why": why[:4], "risks": risks[:4]}

    # ---------------- extra detail for the token page ----------------
    def num(x):
        return f(x)
    praw = [p for p in ((R["data"] or {}).get("included") or []) if p.get("type") == "pool"]
    pools_list = []
    for p in sorted(praw, key=lambda p: -(f(p["attributes"].get("reserve_in_usd")) or 0))[:8]:
        a_ = p["attributes"]
        pc_ = a_.get("price_change_percentage") or {}
        tx_ = (a_.get("transactions") or {}).get("h24") or {}
        pools_list.append({"address": a_.get("address"), "name": a_.get("name"),
                           "dex": (((p.get("relationships") or {}).get("dex") or {}).get("data") or {}).get("id"),
                           "liq": num(a_.get("reserve_in_usd")), "vol24": num((a_.get("volume_usd") or {}).get("h24")),
                           "h1": num(pc_.get("h1")), "h24": num(pc_.get("h24")),
                           "buys": tx_.get("buys"), "sells": tx_.get("sells")})
    mp = main if main else {}
    txn = {k: {"buys": (v or {}).get("buys"), "sells": (v or {}).get("sells"), "traders": (v or {}).get("unique_traders")}
           for k, v in (mp.get("transactions") or {}).items() if k in ("m5", "h1", "h6", "h24")}
    holders_top = [{"rank": h.get("rank"), "address": h.get("address"), "label": h.get("label"), "pct": num(h.get("percentage")), "usd": num(h.get("value"))}
                   for h in ((((R["holders"] or {}).get("data") or {}).get("attributes") or {}).get("holders") or [])[:15]]
    recent = []
    for tr in ((R["trades"] or {}).get("data") or [])[:20]:
        a_ = tr.get("attributes") or {}
        w = a_.get("tx_from_address")
        recent.append({"ts": ts(a_.get("block_timestamp")), "kind": a_.get("kind"), "usd": num(a_.get("volume_in_usd")),
                       "wallet": w, "winner": w in wset, "tx": a_.get("tx_hash")})
    hold_i = info.get("holders") if isinstance(info.get("holders"), dict) else {}
    lp = info.get("launchpad_details") if isinstance(info.get("launchpad_details"), dict) else {}
    detail = {
        "changes": {k: num(v) for k, v in (mp.get("price_change_percentage") or {}).items() if k in ("m5", "h1", "h6", "h24")},
        "txn": txn, "vol": {k: num(v) for k, v in (mp.get("volume_usd") or {}).items() if k in ("m5", "h1", "h6", "h24")},
        "pools": pools_list, "holders_top": holders_top, "recent": recent,
        "gt": {"score": num(info.get("gt_score")), "parts": info.get("gt_score_details"), "verified": info.get("gt_verified")},
        "dist": {k: num(v) for k, v in (hold_i.get("distribution_percentage") or {}).items()},
        "dev": {"address": info.get("developer_address"), "pct": num(info.get("developer_holding_percentage"))},
        "launch": {"graduated": lp.get("completed"), "pct": lp.get("graduation_percentage")} if lp else None,
        "auth": {"mint": info.get("mint_authority"), "freeze": info.get("freeze_authority")},
        "coin": coin,
        "tokenomics": tk,
        "chain": chain,
    }
    detail["gmgn"] = gm
    detail["holders_by_source"] = {"coingecko": hcount, "gmgn": (gm or {}).get("holder_count")}

    return {
        "ok": True,
        "address": addr,
        "token": {"name": info.get("name") or data.get("name"), "symbol": info.get("symbol") or data.get("symbol"),
                  "image": info.get("image_url") or data.get("image_url"), "coingecko_id": info.get("coingecko_coin_id"),
                  "categories": info.get("categories") or [],
                  "links": clean_links(info, addr, main.get("address"))},
        "market": {"price": price, "mcap": mcap, "fdv": fdv, "liquidity": liq, "volume24h": vol24, "buys24h": buys, "sells24h": sells,
                   "change24h": chg24, "age_h": age_h, "holders": hcount, "top10_pct": top10, "pools": len(pools),
                   "main_pool": main.get("address"), "pool_name": main.get("name")},
        "pillars": pil, "signals": S, "verdict": verdict, "exit": exit_sig, "buy": buy, "detail": detail, "deep": deep, "winners": list(wset),
        "smart": smart, "flow": flow,
        "traders": sorted(rows, key=lambda r: -r["pnl"])[:15],
        "holders_chart": [[a, b] for a, b in pts][-200:],
        "errors": {k: _scrub(v) for k, v in errs.items()},
        "meta": {"scanned_at": int(now), "seconds": round(time.time() - t0, 2), "api_calls": cg.STATS["calls"] - calls0,
                 "computed_by": "Canise (scores, labels and thresholds are our own, not CoinGecko fields)",
                 "attribution": "Data by CoinGecko API" + (" · onchain checks by Helius" if helius.enabled() else "") + (" · wallet forensics by GMGN" if gmgn.enabled() else "")},
    }


if __name__ == "__main__":
    import json
    import sys
    r = analyze(sys.argv[1])
    print(json.dumps({k: r[k] for k in ("token", "market", "pillars", "verdict", "exit", "smart", "flow", "errors", "meta") if k in r}, indent=1, ensure_ascii=False, default=str))
