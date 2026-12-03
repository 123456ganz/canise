"""Canise benchmark: does the exit-liquidity signal actually predict bad outcomes?

Forward test. Every radar scan stores a snapshot (signal + price + liquidity). A tracker then records the price
and liquidity of every tracked token every radar round. Here we compare, for each snapshot, what happened
1h / 6h / 24h later.

  bad outcome = price down >= 30%, OR liquidity down >= 50%, OR token no longer has a priced pool ("gone")

Method notes (also shown in the UI):
  * snapshots of the same token are kept at least 1h apart so one episode is not counted many times
  * a token that disappears is counted as a bad outcome (otherwise dead tokens would silently drop out)
  * groups are compared against the base rate of ALL snapshots, so the signal has to beat chance
"""
import os
import sqlite3
import statistics
import time

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "canise.db")
HORIZONS = (1, 6, 24)
BAD_RET, BAD_LIQ, SPACING, TOL = -0.30, 0.5, 3600, 1200


def _agg(rows):
    n = len(rows)
    if not n:
        return {"n": 0, "bad_pct": None, "median_ret_pct": None}
    return {"n": n, "bad_pct": round(sum(r["bad"] for r in rows) / n * 100, 1),
            "median_ret_pct": round(statistics.median(r["ret"] for r in rows) * 100, 1)}


def report(db_path=DB):
    con = sqlite3.connect(db_path)
    snaps = con.execute("SELECT ts,addr,price,liquidity,score,level,exit_state,buy FROM snapshots WHERE exit_state!='UNKNOWN' ORDER BY addr,ts").fetchall()
    prices = {}
    for ts, ad, p, r in con.execute("SELECT ts,addr,price,reserve FROM prices ORDER BY addr,ts"):
        prices.setdefault(ad, []).append((ts, p, r))
    first = con.execute("SELECT MIN(ts) FROM snapshots").fetchone()[0]
    nsnap = con.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0]
    con.close()
    now, last, spaced = time.time(), {}, []
    for s in snaps:
        if s[1] in last and s[0] - last[s[1]] < SPACING:
            continue
        last[s[1]] = s[0]
        spaced.append(s)
    out = {"started": first, "snapshots": nsnap, "episodes": len(spaced), "horizons": {}}
    for h in HORIZONS:
        res = []
        for ts, ad, p0, liq0, score, level, state, buy in spaced:
            target = ts + h * 3600
            if target > now - TOL or not p0:
                continue
            near = [x for x in prices.get(ad, []) if abs(x[0] - target) <= TOL]
            if not near:
                continue
            _, p1, r1 = min(near, key=lambda x: abs(x[0] - target))
            gone = p1 is None
            ret = -1.0 if gone else p1 / p0 - 1
            lratio = (r1 / liq0) if (r1 is not None and liq0) else None
            bad = gone or ret <= BAD_RET or (lratio is not None and lratio <= BAD_LIQ)
            res.append({"state": state, "level": level, "buy": buy, "ret": ret, "bad": bad})
        g = {"ALL": _agg(res),
             "RISK (divergence + exiting)": _agg([r for r in res if r["state"] in ("DIVERGENCE", "EXITING")]),
             "BUY (worth buying today)": _agg([r for r in res if r["buy"] == "BUY"]),
             "ACCUMULATING": _agg([r for r in res if r["state"] == "ACCUMULATING"]),
             "NEUTRAL": _agg([r for r in res if r["state"] == "NEUTRAL"])}
        for lv in ("ok", "warn", "bad"):
            g[f"verdict {lv}"] = _agg([r for r in res if r["level"] == lv])
        base = g["ALL"]["bad_pct"]
        for k, v in g.items():
            v["lift"] = round(v["bad_pct"] / base, 2) if (v["bad_pct"] is not None and base) else None
        out["horizons"][f"{h}h"] = g
    return out


if __name__ == "__main__":
    r = report()
    print(f"snapshots {r['snapshots']} | independent episodes {r['episodes']} | since {time.strftime('%Y-%m-%d %H:%M', time.localtime(r['started'])) if r['started'] else '-'}")
    for h, g in r["horizons"].items():
        print(f"\n== {h} later (bad = price<=-30% or liquidity<=-50% or gone)")
        print(f"{'group':32}{'n':>5}{'bad%':>8}{'median ret%':>13}{'lift':>7}")
        for k, v in g.items():
            print(f"{k:32}{v['n']:>5}{str(v['bad_pct']):>8}{str(v['median_ret_pct']):>13}{str(v['lift']):>7}")
