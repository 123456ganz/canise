# Canise

**Which Solana tokens are worth buying today?** Canise scans every Solana token listed on CoinGecko, scores each one, and gives a plain call: **BUY**, **WATCH** or **AVOID**, with the reasons that decided it.

Built for the *Long Tail: A Solana Hackathon* (CoinGecko API × Superteam).

CoinGecko is the core of the product. Every score starts from CoinGecko data. Optional extra sources (Helius, GMGN) can only **lower** a score, never raise it.

**Live demo:** <https://canise.xyz>

---

## Screenshots

| | |
| --- | --- |
| ![Token list](docs/tokens.jpg)<br>**Tokens**: every Solana token on CoinGecko, with live prices | ![Verdict](docs/verdict.jpg)<br>**Token page**: verdict, score, reasons and GeckoTerminal chart |
| ![Wallets](docs/wallets.jpg)<br>**Wallets**: bundlers, snipers, smart wallets, bots, market makers | ![Security](docs/security.jpg)<br>**Security**: authorities verified onchain, liquidity lock, taxes |
| ![Tokenomics](docs/tokenomics.jpg)<br>**Tokenomics**: circulating vs locked supply, 30-day range | |

---

## What it does

| Page | What you get |
| --- | --- |
| **Tokens** | The full CoinGecko Solana catalog (7,000+ tokens). Tabs: Trending, New, Top volume, Gainers, All, Picks. Search by name, symbol or contract address. Sortable columns, live prices. |
| **Token** | Verdict card (BUY / WATCH / AVOID, score, reasons), live price, GeckoTerminal OHLC chart, copy-address button, social links. Tabs: Overview, Wallets, Holders, Security, Market. |
| **Track record** | Forward test of our own calls: every scan is logged, then re-checked 1h, 6h and 24h later. |
| **How it works** | The scoring method in plain language. |

The interface is dark, dense, and available in English and Indonesian.

### The verdict

Four pillars are combined into one score (0–100):

| Pillar | Weight | Examples of what is checked |
| --- | --- | --- |
| Security | 25% | Mint and freeze authority, transfer tax, honeypot flags |
| Holders | 25% | Holder count, top-10 concentration, creator holdings, bundlers, snipers |
| Market | 20% | Liquidity, liquidity vs FDV, volume vs liquidity, buy/sell balance, supply unlocks |
| Smart money | 30% | Profitable top traders, smart wallets, winner flow |

The call:

- **AVOID**: a hard blocker is present (for example almost no liquidity, creator exited, transfer tax), a divergence or exit signal is active, or the score is below 40.
- **BUY**: no risk flags and a score is available.
- **WATCH**: everything in between.

Risk flags include: score below 65, liquidity under $25k, token younger than 6 hours, up more than 150% or down more than 50% in 24h, low data confidence, creator exit, transfer tax, bundlers holding 35% or more, and less than 30% of supply circulating.

### CoinGecko is the ceiling

```
final score = min( score from CoinGecko-derived signals only,
                   score from all signals incl. Helius and GMGN )
```

The verdict card shows both numbers (for example *CoinGecko score 72 · Extra evidence −7*), and every reason is labelled with the source it came from.

---

## How the CoinGecko API is used

Canise uses the CoinGecko Pro API (Analyst plan). The key stays on the server and is never sent to the browser.

| Endpoint | Used for |
| --- | --- |
| `/coins/list?include_platform=true` | Catalog of all Solana tokens (name, symbol, contract address) for browsing and search |
| `/coins/markets` | Market cap, 24h volume, price changes and logos for the catalog |
| `/coins/{id}` | Tokenomics: circulating, total and max supply, FDV, ATH, rank |
| `/simple/price`, `/search/trending` | SOL price and CoinGecko trending coins in the market bar |
| `/onchain/networks/solana/trending_pools` | Trending tab and the automatic radar |
| `/onchain/networks/solana/new_pools` | New tab |
| `/onchain/networks/solana/pools` | Top volume tab |
| `/onchain/pools/megafilter` | Gainers tab, filtered for real liquidity and volume so dust pumps do not top the list |
| `/onchain/search/pools` | Onchain search for tokens not in the catalog yet (new launches) |
| `/onchain/networks/solana/tokens/{address}` | Price, FDV, market cap, liquidity, pools, transactions |
| `/onchain/networks/solana/tokens/{address}/info` | Metadata, socials, mint and freeze authority, holder data, GT score |
| `/onchain/networks/solana/tokens/{address}/top_holders` | Holder concentration |
| `/onchain/networks/solana/tokens/{address}/holders_chart` | Holder trend |
| `/onchain/networks/solana/tokens/{address}/top_traders` | Trader profit, winners, market-maker detection |
| `/onchain/networks/solana/tokens/{address}/trades` | Live trade feed |
| `/onchain/simple/networks/solana/token_price/{addresses}` | One batch call (100 tokens) for live price, liquidity, market cap and volume in the list |

How it stays consistent and fast:

- **One price source.** The list, the token page and the live updates all use the same onchain price, so the same token never shows two different prices.
- **Near real-time.** The visible list refreshes every 30 s with a single batch call. An open token page refreshes price and trades every 15 s. The catalog refreshes every 30 minutes. This is polling, not streaming.
- **Credit-aware.** A built-in rate limiter, retry on 429/5xx and a TTL cache keep usage far below the plan limit. The automatic radar runs every 30 minutes by default (`RADAR_EVERY`) so a month of continuous running fits inside 500k credits.
- **Liquidity is the sum of pool reserves**, because the token-level reserve figure undercounts compared with what DEX aggregators show.

### Optional extra evidence (not required)

- **Helius** (`HELIUS_API_KEY`): reads the mint account (authorities, Token-2022 extensions such as transfer fees) and creator wallet activity directly from Solana.
- **GMGN** (`GMGN_API_KEY`): bundler, sniper, insider and fresh-wallet shares, smart-money and KOL holders, creator history, honeypot and tax checks.

Without these keys Canise still works; it simply shows fewer signals.

## How Solana is used

- Token addresses are Solana mints; every token page is keyed by mint address.
- Helius reads **mint and freeze authority** and **Token-2022 extensions** straight from the chain, and traces how much of the supply the **creator wallet** has moved out.
- CoinGecko onchain endpoints provide Solana pools (Raydium, Orca, Meteora, pump.fun launches and others), holders, traders and trades.

---

## Run it locally

Requirements: Python 3. There are no dependencies to install (standard library only) and no build step.

```powershell
git clone https://github.com/123456ganz/canise.git
cd canise
copy .env.example .env      # then edit .env
python -X utf8 server.py
```

Open <http://127.0.0.1:8787>.

`.env`:

```
COINGECKO_API_KEY=your_key      # required
COINGECKO_ENV=pro               # pro for Analyst/paid keys, demo for demo keys
PORT=8787
HELIUS_API_KEY=                 # optional
GMGN_API_KEY=                   # optional
```

Hackathon builders can get a free Analyst key here: <https://tally.so/r/4arjxO>.

The first start loads the catalog and market data, which takes roughly 40 seconds. After that the radar scans trending tokens in the background and logs results to a local SQLite file (`canise.db`).

### Project layout

```
server.py    HTTP server, API routes, catalog, radar, snapshot logging
engine.py    Scan pipeline, signals, scoring, verdict
cg.py        CoinGecko client (rate limit, retry, cache)
helius.py    Solana RPC and enhanced transactions (optional)
gmgn.py      GMGN holder forensics and creator history (optional)
bench.py     Forward-test statistics for the Track record page
web/         Static front end (index.html, app.js, self-hosted fonts)
```

### Local API

| Route | Purpose |
| --- | --- |
| `/api/list?kind=&page=&q=&sort=` | Token list (`trending`, `new`, `volume`, `gainers`, `all`, `picks`) and search |
| `/api/token?addr=` | Full scan of one token |
| `/api/live?addr=` | Live price and recent trades |
| `/api/prices?addrs=` | Batch live price, liquidity, market cap |
| `/api/radar` | Latest automatic radar results |
| `/api/market` | SOL price and trending coins |
| `/api/benchmark` | Forward-test results |
| `/api/status` | Server and API usage status |

---

## Track record and honesty

Canise logs every scan and checks what happened 1h, 6h and 24h later. A token counts as a bad outcome if price falls 30% or more, liquidity falls 50% or more, or it no longer has a priced pool. Each group is compared against the base rate of all snapshots, so the signal has to beat chance.

Current limitations:

- The track record is still small. Early samples are too few to claim the signal works; the Track record page shows the numbers as they accumulate.
- All score thresholds (BUY gates, bundler and sniper limits, creator-exit rule, market-maker rule) are our own and not yet validated.
- Holder counts differ between providers (for example CoinGecko and GMGN can disagree by more than 2x). The Holders tab shows both with a warning when they differ by more than 25%.
- Top-trader data is a sample of recent trades, and the CoinGecko trader endpoint is in beta.
- Tokenomics covers supply and FDV only. Unlock schedules and allocation breakdowns are not available from CoinGecko.
- Not financial advice. Canise is a research tool.

## Security

- API keys live in `.env`, which is git-ignored, and are never sent to the browser.
- All token-supplied text is HTML-escaped; links are restricted to `https`; images load only from CoinGecko and GeckoTerminal hosts.
- Per-IP rate limiting on the local API.

## Credits

Market data: [CoinGecko API](https://www.coingecko.com/en/api) and [GeckoTerminal](https://www.geckoterminal.com) (chart embed). Optional on-chain and wallet evidence: [Helius](https://www.helius.dev) and [GMGN](https://gmgn.ai). Fonts: Plus Jakarta Sans and JetBrains Mono (SIL Open Font License).
