"""Canise - Helius client (stdlib only). Independent onchain verification of what CoinGecko reports.

* HELIUS_API_KEY comes from .env, never sent to the browser
* every call is optional: without a key (or on error) Canise just skips the onchain layer
"""
import json
import os
import threading
import time
import urllib.parse
import urllib.request

import cg  # loads .env

_cache = {}
_lock = threading.Lock()
RISKY = {  # Token-2022 extensions that let the creator keep control over holders
    "permanentDelegate": "Creator can move or burn anyone's tokens (permanent delegate)",
    "nonTransferable": "Token cannot be transferred",
    "transferHook": "Every transfer runs custom creator code (transfer hook)",
    "pausableConfig": "Creator can pause all transfers",
    "defaultAccountState": "New accounts may start frozen",
    "mintCloseAuthority": "Creator can close the mint",
}


def key():
    return os.environ.get("HELIUS_API_KEY", "")


def enabled():
    return bool(key())


def _post(url, body, ttl):
    ck = url.split("?")[0] + json.dumps(body, sort_keys=True)
    with _lock:
        hit = _cache.get(ck)
    if hit and hit[0] > time.time():
        return hit[1]
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"content-type": "application/json", "user-agent": "canise/0.1"})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.loads(r.read().decode())
    with _lock:
        _cache[ck] = (time.time() + ttl, data)
    return data


def rpc(method, params, ttl=120):
    d = _post(f"https://mainnet.helius-rpc.com/?api-key={key()}", {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, ttl)
    if d.get("error"):
        raise RuntimeError(str(d["error"].get("message")))
    return d.get("result")


def mint_info(mint):
    """Authorities, supply and Token-2022 extensions read straight from the mint account."""
    v = (rpc("getAccountInfo", [mint, {"encoding": "jsonParsed"}], ttl=300) or {}).get("value") or {}
    data = v.get("data") or {}
    info = (data.get("parsed") or {}).get("info") or {}
    exts = [e.get("extension") for e in info.get("extensions") or []]
    fee = None
    for e in info.get("extensions") or []:
        if e.get("extension") == "transferFeeConfig":
            nf = (e.get("state") or {}).get("newerTransferFee") or {}
            fee = (nf.get("transferFeeBasisPoints") or 0) / 100
    return {"program": data.get("program"), "mint_authority": info.get("mintAuthority"), "freeze_authority": info.get("freezeAuthority"),
            "supply": int(info.get("supply") or 0), "decimals": info.get("decimals") or 0, "extensions": exts,
            "risky": [RISKY[x] for x in exts if x in RISKY], "transfer_fee_pct": fee}


def dev_activity(dev, mint, supply, decimals):
    """What the creator wallet holds now and how much of this token it has sent out (last <=100 txs on its token account)."""
    accts = (rpc("getTokenAccountsByOwner", [dev, {"mint": mint}, {"encoding": "jsonParsed"}], ttl=120) or {}).get("value") or []
    bal = sum(float((((a.get("account") or {}).get("data") or {}).get("parsed") or {}).get("info", {}).get("tokenAmount", {}).get("uiAmount") or 0) for a in accts)
    total = supply / (10 ** decimals) if supply else 0
    out = {"address": dev, "balance_pct": (bal / total * 100) if total else None, "sent_out_pct": 0.0, "swaps_out": 0, "txs": 0, "last_ts": None, "capped": False}
    if not accts:
        return out
    ata = accts[0]["pubkey"]
    sigs = rpc("getSignaturesForAddress", [ata, {"limit": 100}], ttl=120) or []
    out["txs"] = len(sigs)
    out["capped"] = len(sigs) >= 100
    if sigs:
        out["last_ts"] = sigs[0].get("blockTime")
        parsed = _post(f"https://api.helius.xyz/v0/transactions?api-key={key()}", {"transactions": [s["signature"] for s in sigs]}, ttl=120)
        moved = 0.0
        for t in parsed if isinstance(parsed, list) else []:
            for x in t.get("tokenTransfers") or []:
                if x.get("mint") == mint and x.get("fromTokenAccount") == ata:
                    moved += float(x.get("tokenAmount") or 0)
                    if t.get("type") == "SWAP":
                        out["swaps_out"] += 1
        out["sent_out_pct"] = moved / total * 100 if total else 0.0
    return out
