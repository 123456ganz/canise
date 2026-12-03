"use strict";
/* Canise front end. No build step, no dependencies. All text that comes from tokens is escaped. */
const T = {
en: {n_tokens: "Tokens", n_record: "Track record", n_about: "How it works",
 fabout: "A scanner for Solana's long tail: who really holds a token, and whether it is worth a look.", fdata: "Data by CoinGecko API · onchain by Helius · wallets by GMGN",
 h_title: "Solana tokens", h_lead: "Every Solana token listed on CoinGecko, plus brand-new launches. Search by name, symbol or contract address, or click a token to scan it.",
 ph: "Search by name, symbol or contract address…", search: "Search",
 k_trending: "Trending", legit: "Legit only", legitTip: "Hides likely junk: needs a CoinGecko listing (or a proven onchain token), at least $10k liquidity, and no AVOID call from our scan. Search always finds any token.", hiddenN: "hidden by Legit only", legitEmptyNew: "Brand-new pools cannot be vetted yet: they have almost no liquidity or history. See New listings for newly listed CoinGecko tokens, or turn off Legit only to browse them at your own risk.", legitEmpty: "Nothing here passes the Legit filter (young or unlisted tokens are hidden). Turn off Legit only to see them, at your own risk.", k_new: "New pools", k_listed: "New listings", k_volume: "Top volume", k_gainers: "Gainers", k_all: "All tokens", k_picks: "Canise picks",
 c_token: "Token", c_price: "Price", c_1h: "1h", c_24h: "24h", c_vol: "Volume 24h", c_liq: "Liquidity", c_mcap: "Mkt cap", c_age: "Age", c_canise: "Canise",
 scan: "Scan", prev: "Previous", next: "Next", more: "Load more", of: "of", tokens: "tokens", noRes: "No token found. If you pasted a contract address, press Enter to scan it directly.",
 loadingList: "Loading tokens…", warm: "The full CoinGecko catalog is still loading, try again in a moment.", catInfo: "tokens in the CoinGecko catalog",
 picksNote: "Tokens Canise has scanned in the background. The radar refreshes every 30 minutes.", picksEmpty: "The first radar scan is still running. Check back in a minute.",
 call: {BUY: "Worth a look", WATCH: "Watch", AVOID: "Avoid"}, callNone: "Not scanned",
 back: "All tokens", scanning: "Scanning token", scanningSub: "Reading market data, holders and top traders from CoinGecko, then onchain checks and wallet forensics. This takes 5 to 15 seconds.",
 s1: "CoinGecko: market, holders, top traders", s2: "Helius: onchain authorities and creator wallet", s3: "GMGN: bundlers, snipers, smart wallets, creator history",
 tabs: {overview: "Overview", wallets: "Wallets", holders: "Holders", security: "Security", market: "Market"},
 lvl: {ok: "Looks OK", warn: "Be careful", bad: "Avoid", unknown: "Unknown"}, score: "Score", conf: "confidence",
 why: "Why", risk: "What holds it back", disc: "Screening tool, not financial advice. Scores and labels are Canise's own calculation.",
 say: {DIVERGENCE: "Winners are selling while newcomers buy in.", EXITING: "The most profitable wallets are selling.", ACCUMULATING: "The most profitable wallets are buying.", NEUTRAL: "No clear move from the most profitable wallets.", UNKNOWN: "Too new to tell."},
 price: "Price", liq: "Liquidity", mcap: "Market cap", fdv: "FDV", holders: "Holders", top10: "Top 10 own", age: "Age", vol: "Volume 24h", ch24: "24h", pools: "Pools",
 chart: "Price chart", nochart: "No chart for this token yet.",
 m_win: "What the most profitable wallets are doing", m_sell: "Selling", m_buy: "Buying", m_note: "Net share of recent trading volume by the top 50 wallets by profit.", m_hold: "Holders vs. yesterday", m_less: "Leaving", m_more: "Arriving",
 bots: "of the winners' profit goes to bot-like wallets.", pillars: "Score breakdown", reasons: "Signals",
 P: {security: ["Safety", "Can the creator mint more or freeze wallets?"], holders: ["Ownership", "Spread out, or held by a few?"], market: ["Liquidity and market", "Enough depth to sell later?"], smart: ["Smart money", "What are profitable wallets doing?"]},
 fx: "Wallet forensics", fxsub: "Who really holds this token. Source: GMGN.", sh_bundler: "Bundlers", sh_sniper: "Snipers", sh_insider: "Insiders", sh_fresh: "Fresh wallets", sh_bot: "Bots", sh_dev_team: "Dev team", sh_entrapment: "Entrapment traders",
 tip_bundler: "Wallets that bought together in the first blocks, usually one person", tip_sniper: "Bought within seconds of launch", tip_insider: "Linked to the creator or early insiders", tip_fresh: "Wallet created just before buying", tip_bot: "Automated trading wallets", tip_dev_team: "Creator and linked wallets", tip_entrapment: "Traders who lure buyers in",
 smart: "Smart money and KOLs", still: "still holding", wal: "Wallet", bought: "Bought", real: "Realized profit", hld: "Holding", sold: "Exited", nosm: "No smart wallet or KOL is listed for this token.",
 crew: "Creator history", crn: "Tokens launched", crm: "Graduated", cra: "Still alive (mcap over $10k)", crb: "Best token", crr: "Risk", rl: {high: "High", med: "Medium", low: "Low", new: "New creator"}, recent: "Recent launches",
 cs: {creator_close: "Creator sold everything", creator_hold: "Creator still holds", creator_add: "Creator is adding", creator_buy: "Creator bought more"},
 top: "Most profitable wallets", pnl: "Profit", trd: "Trades", mm: "market maker", bot: "BOT", latest: "Latest trades", type: "Type", usd: "Value", buy: "Buy", sell: "Sell", tt: "top trader",
 dist: "Supply distribution", d1: "Top 10", d2: "11–20", d3: "21–40", d4: "Everyone else", topH: "Top holders", rank: "#", lbl: "Label", share: "Share", hch: "Holders, last 7 days", none: "No data",
 safe: "Contract and safety", gt: "GeckoTerminal trust score", mint: "Mint authority", freeze: "Freeze authority", off: "Revoked", on: "ACTIVE", dev: "Creator holds", launch: "Launchpad graduation", done: "Graduated",
 chain: "Verified onchain (Helius)", agree: "Matches CoinGecko", differ: "Differs from CoinGecko: onchain value used", prog: "Token program", ext: "Extensions", fee: "Transfer tax", cbal: "Creator holds now", cout: "Creator sent out", cswap: "via swaps", cdev: "Creator wallet",
 lp: "Liquidity burned / locked", tax: "Buy / sell tax", hp: "Honeypot", yes: "Yes", no: "No", unk: "Unknown",
 chg: "Price change", act: "Activity (main pool)", win: "Window", buys: "Buys", sells: "Sells", traders: "Traders", pool: "Pool", dex: "DEX", poolsT: "Liquidity pools",
 cgl: "CoinGecko listing", nolist: "Not listed on CoinGecko yet: onchain data only.", rk: "Market cap rank", ath: "All-time high", fromath: "From ATH", circ: "Circulating supply", tot: "Total supply", r30: "30-day range", r30lo: "30d low", r30hi: "30d high", r30pos: "Position in range", tokT: "Tokenomics", tokSub: "Detected automatically from CoinGecko supply data", mxs: "Max supply", circp: "Circulating share", lockp: "Not yet circulating", fdvmc: "FDV / market cap", tkNone: "No supply data on CoinGecko for this token.", tkCirc: "Circulating", tkLock: "Not circulating", watch: "Watchlists",
 liveL: "Live", upd: "updated", ago_s: "s ago", pricesEvery: "Prices refresh every 30 seconds", core: "CoinGecko score", coreSub: "From CoinGecko data only. Extra evidence from Helius and GMGN can lower it, never raise it.", extra: "Extra evidence", srcCG: "CoinGecko", srcHolders: "Holder count by source", srcDiff: "Sources disagree by more than 25%. Holder counting differs per provider, so treat the exact number with care.",
 recT: "Does the signal actually work?", recLead: "Every scan is logged, then checked 1, 6 and 24 hours later. Crashed means price down 30% or more, liquidity down 50% or more, or no priced pool left. Early samples are small.",
 bgrp: "Group", bn: "Tokens", bbad: "Crashed", bvs: "vs. average", later: "later", bwait: "Collecting results. The first check lands one hour after the first scan; 6h and 24h follow.",
 g: {BUY: "Called worth a look", RISK: "Flagged: trap risk or winners leaving", ACC: "Winners buying", ALL: "All scanned tokens"}, bsince: "Logging since", bsnap: "scans", bepi: "independent cases",
 aboutT: "How Canise works",
 about: [["1. Find the token", "Every Solana token CoinGecko lists is searchable, plus new onchain launches from CoinGecko's trending and new-pool feeds."],
         ["2. Scan it", "Canise pulls market data, holders and the 50 most profitable wallets from CoinGecko, checks the mint account directly with Helius, and adds bundler, sniper, insider and smart-wallet data from GMGN."],
         ["3. Get a call", "Four pillars (safety, ownership, liquidity, smart money) become one score and a label: Worth a look, Watch or Avoid, with the reasons that decided it."],
         ["4. Check the track record", "Every scan is stored and re-checked later. The Track record page shows whether the labels beat chance. Until it fills up, treat the labels as unproven."]],
 aboutN: "Thresholds are Canise's own and not CoinGecko fields. Top-trader data is in beta at CoinGecko and the winner flow uses a small, recent sample of trades."},
id: {n_tokens: "Token", n_record: "Rekam jejak", n_about: "Cara kerja",
 fabout: "Pemindai token long tail Solana: siapa yang sebenarnya memegang token, dan apakah layak dilirik.", fdata: "Data oleh CoinGecko API · onchain oleh Helius · dompet oleh GMGN",
 h_title: "Token Solana", h_lead: "Semua token Solana yang terdaftar di CoinGecko, ditambah peluncuran baru. Cari lewat nama, simbol, atau alamat kontrak, atau klik token untuk memindainya.",
 ph: "Cari nama, simbol, atau alamat kontrak…", search: "Cari",
 k_trending: "Trending", legit: "Hanya yang legit", legitTip: "Menyembunyikan token yang kemungkinan sampah: harus terdaftar di CoinGecko (atau token onchain yang terbukti), likuiditas minimal $10 rb, dan tidak berstatus AVOID dari scan kami. Pencarian tetap menemukan token apa pun.", hiddenN: "disembunyikan filter", legitEmptyNew: "Pool yang baru dibuat belum bisa diperiksa: likuiditas dan riwayatnya hampir kosong. Lihat Listing baru untuk token yang baru terdaftar di CoinGecko, atau matikan filter untuk melihatnya dengan risiko sendiri.", legitEmpty: "Tidak ada yang lolos filter Legit (token muda atau belum terdaftar disembunyikan). Matikan filter untuk melihatnya, risiko Anda sendiri.", k_new: "Pool baru", k_listed: "Listing baru", k_volume: "Volume tertinggi", k_gainers: "Naik terbesar", k_all: "Semua token", k_picks: "Pilihan Canise",
 c_token: "Token", c_price: "Harga", c_1h: "1j", c_24h: "24j", c_vol: "Volume 24j", c_liq: "Likuiditas", c_mcap: "Mkt cap", c_age: "Umur", c_canise: "Canise",
 scan: "Pindai", prev: "Sebelumnya", next: "Berikutnya", more: "Muat lagi", of: "dari", tokens: "token", noRes: "Token tidak ditemukan. Kalau yang ditempel adalah alamat kontrak, tekan Enter untuk memindainya langsung.",
 loadingList: "Memuat token…", warm: "Katalog lengkap CoinGecko masih dimuat, coba lagi sebentar.", catInfo: "token di katalog CoinGecko",
 picksNote: "Token yang sudah dipindai Canise di latar belakang. Radar diperbarui tiap 30 menit.", picksEmpty: "Pemindaian radar pertama masih berjalan. Cek lagi sebentar.",
 call: {BUY: "Layak dilirik", WATCH: "Pantau", AVOID: "Hindari"}, callNone: "Belum dipindai",
 back: "Semua token", scanning: "Memindai token", scanningSub: "Membaca data pasar, holder, dan top trader dari CoinGecko, lalu cek onchain dan forensik dompet. Butuh 5 sampai 15 detik.",
 s1: "CoinGecko: pasar, holder, top trader", s2: "Helius: authority onchain dan dompet pembuat", s3: "GMGN: bundler, sniper, smart wallet, riwayat pembuat",
 tabs: {overview: "Ringkasan", wallets: "Dompet", holders: "Holder", security: "Keamanan", market: "Pasar"},
 lvl: {ok: "Terlihat aman", warn: "Hati-hati", bad: "Hindari", unknown: "Belum jelas"}, score: "Skor", conf: "keyakinan",
 why: "Alasan", risk: "Yang menahan", disc: "Alat penyaring, bukan saran keuangan. Skor dan label adalah hitungan Canise sendiri.",
 say: {DIVERGENCE: "Pemenang menjual sementara pendatang baru membeli.", EXITING: "Dompet paling untung sedang menjual.", ACCUMULATING: "Dompet paling untung sedang membeli.", NEUTRAL: "Tidak ada gerakan jelas dari dompet paling untung.", UNKNOWN: "Terlalu baru untuk dinilai."},
 price: "Harga", liq: "Likuiditas", mcap: "Market cap", fdv: "FDV", holders: "Holder", top10: "10 teratas", age: "Umur", vol: "Volume 24j", ch24: "24j", pools: "Pool",
 chart: "Grafik harga", nochart: "Belum ada grafik untuk token ini.",
 m_win: "Apa yang dilakukan dompet paling untung", m_sell: "Jual", m_buy: "Beli", m_note: "Porsi bersih volume transaksi terbaru oleh 50 dompet teratas berdasarkan profit.", m_hold: "Holder vs. kemarin", m_less: "Keluar", m_more: "Masuk",
 bots: "profit pemenang diambil dompet mirip bot.", pillars: "Rincian skor", reasons: "Sinyal",
 P: {security: ["Keamanan", "Bisa cetak ulang atau bekukan dompet?"], holders: ["Kepemilikan", "Tersebar, atau dipegang segelintir?"], market: ["Likuiditas dan pasar", "Cukup dalam untuk menjual nanti?"], smart: ["Smart money", "Apa yang dilakukan dompet untung?"]},
 fx: "Forensik dompet", fxsub: "Siapa yang sebenarnya memegang token ini. Sumber: GMGN.", sh_bundler: "Bundler", sh_sniper: "Sniper", sh_insider: "Insider", sh_fresh: "Dompet baru", sh_bot: "Bot", sh_dev_team: "Tim dev", sh_entrapment: "Trader penjebak",
 tip_bundler: "Dompet yang membeli bersamaan di blok awal, biasanya satu orang", tip_sniper: "Membeli dalam hitungan detik setelah peluncuran", tip_insider: "Terkait pembuat atau orang dalam", tip_fresh: "Dompet dibuat tepat sebelum membeli", tip_bot: "Dompet trading otomatis", tip_dev_team: "Pembuat dan dompet terkait", tip_entrapment: "Trader yang memancing pembeli",
 smart: "Smart money dan KOL", still: "masih memegang", wal: "Dompet", bought: "Beli", real: "Profit terealisasi", hld: "Memegang", sold: "Sudah keluar", nosm: "Tidak ada smart wallet atau KOL yang terdaftar untuk token ini.",
 crew: "Riwayat pembuat", crn: "Token diluncurkan", crm: "Lulus", cra: "Masih hidup (mcap di atas $10k)", crb: "Token terbaik", crr: "Risiko", rl: {high: "Tinggi", med: "Sedang", low: "Rendah", new: "Pembuat baru"}, recent: "Peluncuran terbaru",
 cs: {creator_close: "Pembuat sudah jual semua", creator_hold: "Pembuat masih memegang", creator_add: "Pembuat menambah", creator_buy: "Pembuat beli lagi"},
 top: "Dompet paling untung", pnl: "Profit", trd: "Transaksi", mm: "market maker", bot: "BOT", latest: "Transaksi terbaru", type: "Jenis", usd: "Nilai", buy: "Beli", sell: "Jual", tt: "top trader",
 dist: "Distribusi supply", d1: "10 teratas", d2: "11–20", d3: "21–40", d4: "Sisanya", topH: "Holder terbesar", rank: "#", lbl: "Label", share: "Porsi", hch: "Holder, 7 hari terakhir", none: "Tidak ada data",
 safe: "Kontrak dan keamanan", gt: "Skor kepercayaan GeckoTerminal", mint: "Mint authority", freeze: "Freeze authority", off: "Dicabut", on: "AKTIF", dev: "Pembuat memegang", launch: "Kelulusan launchpad", done: "Lulus",
 chain: "Terverifikasi onchain (Helius)", agree: "Cocok dengan CoinGecko", differ: "Beda dari CoinGecko: nilai onchain dipakai", prog: "Program token", ext: "Ekstensi", fee: "Pajak transfer", cbal: "Pembuat memegang kini", cout: "Pembuat kirim keluar", cswap: "lewat swap", cdev: "Dompet pembuat",
 lp: "Likuiditas dibakar / dikunci", tax: "Pajak beli / jual", hp: "Honeypot", yes: "Ya", no: "Tidak", unk: "Tidak diketahui",
 chg: "Perubahan harga", act: "Aktivitas (pool utama)", win: "Rentang", buys: "Beli", sells: "Jual", traders: "Trader", pool: "Pool", dex: "DEX", poolsT: "Pool likuiditas",
 cgl: "Listing CoinGecko", nolist: "Belum terdaftar di CoinGecko: hanya data onchain.", rk: "Peringkat market cap", ath: "Harga tertinggi", fromath: "Dari ATH", circ: "Supply beredar", tot: "Total supply", r30: "Rentang 30 hari", r30lo: "Terendah 30h", r30hi: "Tertinggi 30h", r30pos: "Posisi dalam rentang", tokT: "Tokenomics", tokSub: "Terdeteksi otomatis dari data supply CoinGecko", mxs: "Max supply", circp: "Porsi beredar", lockp: "Belum beredar", fdvmc: "FDV / market cap", tkNone: "Tidak ada data supply di CoinGecko untuk token ini.", tkCirc: "Beredar", tkLock: "Belum beredar", watch: "Watchlist",
 liveL: "Live", upd: "diperbarui", ago_s: "dtk lalu", pricesEvery: "Harga diperbarui tiap 30 detik", core: "Skor CoinGecko", coreSub: "Hanya dari data CoinGecko. Bukti tambahan dari Helius dan GMGN bisa menurunkannya, tidak pernah menaikkan.", extra: "Bukti tambahan", srcCG: "CoinGecko", srcHolders: "Jumlah holder per sumber", srcDiff: "Sumber berbeda lebih dari 25%. Cara hitung holder tiap penyedia berbeda, jadi angka pastinya jangan dipegang terlalu erat.",
 recT: "Apakah sinyalnya benar-benar bekerja?", recLead: "Setiap pemindaian dicatat, lalu dicek 1, 6, dan 24 jam kemudian. Anjlok berarti harga turun 30% atau lebih, likuiditas turun 50% atau lebih, atau tidak ada pool berharga lagi. Sampel awal masih kecil.",
 bgrp: "Kelompok", bn: "Token", bbad: "Anjlok", bvs: "vs. rata-rata", later: "kemudian", bwait: "Mengumpulkan hasil. Cek pertama muncul satu jam setelah pemindaian pertama; 6j dan 24j menyusul.",
 g: {BUY: "Disebut layak dilirik", RISK: "Ditandai: risiko jebakan atau pemenang keluar", ACC: "Pemenang beli", ALL: "Semua token yang dipindai"}, bsince: "Dicatat sejak", bsnap: "pemindaian", bepi: "kasus independen",
 aboutT: "Cara kerja Canise",
 about: [["1. Temukan token", "Semua token Solana yang terdaftar di CoinGecko bisa dicari, ditambah peluncuran baru dari feed trending dan pool baru CoinGecko."],
         ["2. Pindai", "Canise mengambil data pasar, holder, dan 50 dompet paling untung dari CoinGecko, memeriksa akun mint langsung lewat Helius, lalu menambah data bundler, sniper, insider, dan smart wallet dari GMGN."],
         ["3. Dapat keputusan", "Empat pilar (keamanan, kepemilikan, likuiditas, smart money) menjadi satu skor dan label: Layak dilirik, Pantau, atau Hindari, lengkap dengan alasannya."],
         ["4. Cek rekam jejak", "Setiap pemindaian disimpan dan dicek ulang nanti. Halaman Rekam jejak menunjukkan apakah labelnya mengalahkan kebetulan. Sebelum terisi, anggap label belum terbukti."]],
 aboutN: "Ambang batas adalah milik Canise, bukan field CoinGecko. Data top trader masih beta di CoinGecko dan aliran pemenang memakai sampel transaksi yang kecil dan baru."}
};
let L = localStorage.lang === "id" ? "id" : "en";
const t = k => T[L][k] ?? T.en[k] ?? k;
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const ICON = {copy: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/></svg>',
  ext: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M8 7h9v9"/></svg>'};
const ADDR = /^[1-9A-HJ-NP-Za-km-z]{32,44}$/;
const okImg = u => /^https:\/\/(coin-images\.coingecko\.com|assets\.geckoterminal\.com)\//.test(u || "");
const av = (x, sym) => okImg(x) ? `<img class="av" src="${esc(x)}" alt="" loading="lazy" referrerpolicy="no-referrer" data-l="${esc((sym || "?").slice(0, 1).toUpperCase())}">` : `<span class="av">${esc((sym || "?").slice(0, 1).toUpperCase())}</span>`;
document.addEventListener("error", e => { const i = e.target; if (i && i.tagName === "IMG" && i.classList.contains("av")) { const s = document.createElement("span"); s.className = "av"; s.textContent = i.dataset.l || "?"; i.replaceWith(s) } }, true);
const short = a => a ? a.slice(0, 4) + "…" + a.slice(-4) : "–";
const fmt = v => { if (v == null || !isFinite(v)) return "–"; const a = Math.abs(v); for (const [d, u] of [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e3, "k"]]) if (a >= d * .9995) return (v < 0 ? "-" : "") + "$" + (a / d).toFixed(a / d >= 100 ? 0 : 1) + u; return (v < 0 ? "-" : "") + "$" + a.toFixed(a >= 100 ? 0 : 2) };
const num = v => v == null || !isFinite(v) ? "–" : Math.abs(v) >= 1e9 ? (v / 1e9).toFixed(2) + "B" : Math.abs(v) >= 1e6 ? (v / 1e6).toFixed(2) + "M" : Math.abs(v) >= 1e3 ? (v / 1e3).toFixed(1) + "k" : String(Math.round(v));
const pc = (v, d = 1) => v == null || !isFinite(v) ? "–" : (v > 0 ? "+" : "") + (Math.abs(v) >= 1e6 ? (v / 1e6).toFixed(1) + "M" : Math.abs(v) >= 1e4 ? (v / 1e3).toFixed(1) + "k" : Math.abs(v) >= 1e3 ? Math.round(v).toLocaleString("en-US") : v.toFixed(d)) + "%";
const cls = v => v == null ? "mut" : v > .05 ? "pos" : v < -.05 ? "neg" : "mut";
const pf = v => { if (v == null || !isFinite(v)) return "–"; if (v >= 100) return "$" + v.toLocaleString(undefined, {maximumFractionDigits: 2}); if (v >= 1) return "$" + v.toFixed(3); if (v === 0) return "$0"; const z = Math.floor(Math.log10(v)); return "$" + v.toFixed(Math.min(12, Math.max(4, 3 - z))) };
const age = h => h == null ? "–" : h < 1 ? Math.max(1, Math.round(h * 60)) + "m" : h < 48 ? Math.round(h) + "h" : h < 24 * 90 ? Math.round(h / 24) + "d" : Math.round(h / 24 / 30) + "mo";
const ago = ts => { if (!ts) return "–"; const m = Math.max(0, Math.round((Date.now() / 1000 - ts) / 60)); return m < 60 ? m + "m" : m < 1440 ? Math.round(m / 60) + "h" : Math.round(m / 1440) + "d" };
const caBtn = a => `<button class="cp" data-copy="${esc(a)}" title="Copy" aria-label="Copy">${ICON.copy}</button>`;
function toast(m) { const e = $("#toast"); e.textContent = m; e.classList.add("on"); clearTimeout(toast.t); toast.t = setTimeout(() => e.classList.remove("on"), 1400) }
document.addEventListener("click", async e => { const b = e.target.closest("[data-copy]"); if (!b) return; e.stopPropagation(); e.preventDefault(); const x = b.dataset.copy; try { await navigator.clipboard.writeText(x) } catch (_) { const a = document.createElement("textarea"); a.value = x; document.body.appendChild(a); a.select(); document.execCommand("copy"); a.remove() } toast(L === "id" ? "Alamat disalin" : "Address copied") });
const callPill = c => c ? `<span class="pill c-${esc(c.call)}">${esc(t("call")[c.call])}${c.score != null ? " · " + c.score : ""}</span>` : `<span class="mut">–</span>`;
const api = async u => { const r = await fetch(u); return r.json() };

/* ---------------- router ---------------- */
function route() {
  const h = location.hash.replace(/^#\/?/, "");
  const [a, b, c] = h.split("/");
  document.querySelectorAll("#nav a").forEach(x => x.classList.toggle("on", (a === "" && x.dataset.r === "list") || (a === "token" && x.dataset.r === "list") || x.dataset.r === a));
  window.scrollTo(0, 0);
  if (a === "token" && ADDR.test(b || "")) return tokenView(b, c || "overview");
  if (a === "record") return recordView();
  if (a === "about") return aboutView();
  return listView();
}
addEventListener("hashchange", route);
function applyText() {
  document.querySelectorAll("[data-t]").forEach(e => e.textContent = t(e.dataset.t));
  document.documentElement.lang = L;
  document.querySelectorAll(".lang button").forEach(b => b.classList.toggle("on", b.dataset.l === L));
}
document.querySelectorAll(".lang button").forEach(b => b.onclick = () => { L = b.dataset.l; localStorage.lang = L; applyText(); route(); loadMkt() });

/* ---------------- token list ---------------- */
const LS = {legit: true, hidden: 0, kind: "trending", page: 1, q: "", sort: "mcap", rows: [], total: 0, more: false, catalog: 0, ready: true, loading: false};
const ROW = {};
const KINDS = ["trending", "new", "listed", "volume", "gainers", "all", "picks"];
function listView() {
  $("#app").innerHTML = `<div class="ph"><h1>${esc(t("h_title"))}</h1><p>${esc(t("h_lead"))}</p></div>
   <div class="bar"><form class="search" id="sf"><input id="q" autocomplete="off" spellcheck="false" placeholder="${esc(t("ph"))}" value="${esc(LS.q)}" aria-label="Search"><button class="btn">${esc(t("search"))}</button></form>
   <button type="button" class="btn lg${LS.legit ? " on" : ""}" id="lg" title="${esc(t("legitTip"))}">${esc(t("legit"))}</button>
   <div class="seg" id="seg">${KINDS.map(k => `<button data-k="${k}" class="${!LS.q && LS.kind === k ? "on" : ""}">${esc(t("k_" + k))}</button>`).join("")}</div></div>
   <div id="lnote" class="note"></div><div class="card tw" id="lt"></div><div id="pg"></div>`;
  $("#lg").onclick = () => { LS.legit = !LS.legit; $("#lg").classList.toggle("on", LS.legit); LS.page = 1; LS.rows = []; loadList() };
  $("#seg").onclick = e => { const b = e.target.closest("button"); if (!b) return; LS.kind = b.dataset.k; LS.q = ""; LS.page = 1; LS.rows = []; $("#q").value = ""; loadList(); document.querySelectorAll("#seg button").forEach(x => x.classList.toggle("on", x === b)) };
  let tm; $("#q").oninput = e => { clearTimeout(tm); tm = setTimeout(() => { LS.q = e.target.value.trim(); LS.page = 1; LS.rows = []; document.querySelectorAll("#seg button").forEach(x => x.classList.toggle("on", !LS.q && x.dataset.k === LS.kind)); loadList() }, 350) };
  $("#sf").onsubmit = e => { e.preventDefault(); const q = $("#q").value.trim(); if (ADDR.test(q)) { location.hash = "#/token/" + q; return } LS.q = q; LS.page = 1; loadList() };
  if (LS.rows.length) drawList(); else loadList();
}
async function loadList(append) {
  const lt = $("#lt"); if (!lt) return;
  if (!append) lt.innerHTML = `<div class="load">${esc(t("loadingList"))}</div>`;
  const my = JSON.stringify([LS.kind, LS.q, LS.page, LS.sort]);
  LS.token = my;
  let d;
  try { d = await api(`/api/list?kind=${LS.kind}&page=${LS.page}&sort=${LS.sort}&q=${encodeURIComponent(LS.q)}&legit=${LS.legit ? 1 : 0}`) } catch (e) { d = {ok: false} }
  if (LS.token !== my || !$("#lt")) return;
  if (!d.ok) { $("#lt").innerHTML = `<div class="err">${esc(d.error || "Error")}</div>`; return }
  LS.rows = append ? LS.rows.concat(d.rows) : d.rows; LS.total = d.total ?? LS.rows.length; LS.more = d.more; LS.catalog = d.catalog || LS.catalog; LS.ready = d.ready !== false; LS.per = d.per; LS.hidden = (append ? LS.hidden : 0) + (d.hidden || 0);
  d.rows.forEach(r => ROW[r.address] = r);
  drawList();
}
function drawList() {
  const lt = $("#lt"); if (!lt) return;
  const paged = LS.kind === "all" || LS.q;
  $("#lnote").textContent = (LS.kind === "picks" && !LS.q ? t("picksNote") : LS.catalog ? `${LS.catalog.toLocaleString()} ${t("catInfo")}` : "") + " · " + t("pricesEvery") + (LS.legit && !LS.q && LS.hidden ? ` · ${LS.hidden} ${t("hiddenN")}` : "");
  if (!LS.rows.length && LS.legit && !LS.q && LS.hidden) { lt.innerHTML = `<div class="load">${esc(t(LS.kind === "new" ? "legitEmptyNew" : "legitEmpty"))}</div>`; $("#pg").innerHTML = ""; return }
  if (!LS.rows.length) { lt.innerHTML = `<div class="load">${esc(LS.kind === "picks" && !LS.q ? t("picksEmpty") : !LS.ready && (LS.kind === "all" || LS.q) ? t("warm") : t("noRes"))}</div>`; $("#pg").innerHTML = ""; return }
  const sortable = paged ? {c_price: "price", c_24h: "ch24h", c_vol: "volume", c_mcap: "mcap"} : {};
  const th = (k, cls_ = "num") => `<th class="${cls_}${sortable[k] ? " srt" : ""}" ${sortable[k] ? `data-s="${sortable[k]}"` : ""}>${esc(t(k))}${sortable[k] && LS.sort === sortable[k] ? " ↓" : ""}</th>`;
  const off = paged ? ((LS.page - 1) * (LS.per || 50)) : 0;
  lt.innerHTML = `<table class="list"><thead><tr><th class="rank">#</th><th>${esc(t("c_token"))}</th>${th("c_price")}${th("c_1h")}${th("c_24h")}${th("c_vol")}<th class="num hide-m">${esc(t("c_liq"))}</th>${th("c_mcap")}<th class="num hide-m">${esc(t("c_age"))}</th><th>${esc(t("c_canise"))}</th><th></th></tr></thead><tbody>${LS.rows.map((r, i) => `<tr data-a="${esc(r.address)}"><td class="rank">${off + i + 1}</td>
    <td><div class="tk">${av(r.image, r.symbol)}<div><b>${esc(r.name || "?")} <span class="mut" style="font-weight:600">${esc(r.symbol || "")}</span></b><small>${esc(short(r.address))}${caBtn(r.address)}</small></div></div></td>
    <td class="num px">${pf(r.price)}</td><td class="num ${cls(r.ch1h)}">${pc(r.ch1h)}</td><td class="num ${cls(r.ch24h)}">${pc(r.ch24h)}</td><td class="num">${fmt(r.volume)}</td><td class="num hide-m lq">${fmt(r.liquidity)}</td><td class="num mc">${fmt(r.fdv)}</td><td class="num hide-m">${age(r.age_h)}</td>
    <td>${r.canise ? callPill(r.canise) : `<button class="scanbtn">${esc(t("scan"))}</button>`}</td><td class="mut">›</td></tr>`).join("")}</tbody></table>`;
  lt.querySelectorAll("tbody tr").forEach(tr => tr.onclick = () => { location.hash = "#/token/" + tr.dataset.a });
  lt.querySelectorAll("th.srt").forEach(h => h.onclick = () => { LS.sort = h.dataset.s; LS.page = 1; loadList() });
  const pg = $("#pg");
  if (paged) {
    const per = LS.per || 50, pages = Math.max(1, Math.ceil(LS.total / per));
    pg.innerHTML = pages > 1 ? `<div class="pager"><button id="pp" ${LS.page <= 1 ? "disabled" : ""}>‹ ${esc(t("prev"))}</button><span>${LS.page} ${esc(t("of"))} ${pages} · ${LS.total.toLocaleString()} ${esc(t("tokens"))}</span><button id="pn" ${LS.page >= pages ? "disabled" : ""}>${esc(t("next"))} ›</button></div>` : "";
    if ($("#pp")) { $("#pp").onclick = () => { LS.page--; loadList() }; $("#pn").onclick = () => { LS.page++; loadList() } }
  } else {
    pg.innerHTML = LS.more ? `<button class="more" id="mr">${esc(t("more"))}</button>` : "";
    if ($("#mr")) $("#mr").onclick = () => { LS.page++; loadList(true) };
  }
}

/* ---------------- token page ---------------- */
let cur = null, curTab = "overview", curAddr = null;
async function tokenView(addr, tab) {
  curTab = tab;
  if (cur && cur.ok && cur.address === addr) return drawToken();
  curAddr = addr; cur = null;
  const row = ROW[addr];
  $("#app").innerHTML = `<button class="back" id="bk">‹ ${esc(t("back"))}</button>
   <div class="thead">${row ? av(row.image, row.symbol) : ""}<div><h1>${esc(row ? row.name : short(addr))} <span>${esc(row ? row.symbol : "")}</span></h1><span class="ca">${esc(addr)}${caBtn(addr)}</span></div></div>
   <div class="card scan"><div class="spin"></div><h2>${esc(t("scanning"))}</h2><p>${esc(t("scanningSub"))}</p><div class="steps"><span>${esc(t("s1"))}</span><span>${esc(t("s2"))}</span><span>${esc(t("s3"))}</span></div></div>`;
  $("#bk").onclick = () => { location.hash = "#/" };
  let r; try { r = await api("/api/token?addr=" + encodeURIComponent(addr)) } catch (e) { r = {ok: false, error: String(e)} }
  if (curAddr !== addr) return;
  cur = r; drawToken();
}
function setTab(k) { curTab = k; history.replaceState(null, "", `#/token/${curAddr}/${k}`); drawToken(true) }
function drawToken(keepScroll) {
  const r = cur;
  if (!r || !r.ok) { $("#app").innerHTML = `<button class="back" id="bk">‹ ${esc(t("back"))}</button><div class="err">${esc((r && r.error) || "Error")}</div>`; $("#bk").onclick = () => { location.hash = "#/" }; return }
  const m = r.market, b = r.buy, v = r.verdict, ch = r.detail && r.detail.changes || {};
  const links = ["website", "x", "telegram", "discord", "coingecko", "geckoterminal", "solscan"].filter(k => r.token.links && /^https:\/\/[^\s"'<>]+$/.test(r.token.links[k] || ""));
  const LN = {website: "Website", x: "X", telegram: "Telegram", discord: "Discord", coingecko: "CoinGecko", geckoterminal: "GeckoTerminal", solscan: "Solscan"};
  const sc = x => x >= 65 ? "var(--grn)" : x >= 40 ? "var(--amb)" : "var(--red)";
  const tabs = ["overview", "wallets", "holders", "security", "market"];
  $("#app").innerHTML = `<button class="back" id="bk">‹ ${esc(t("back"))}</button>
   <div class="thead">${av(r.token.image, r.token.symbol)}<div><h1>${esc(r.token.name || "?")} <span>${esc(r.token.symbol || "")}</span></h1><span class="ca">${esc(r.address)}${caBtn(r.address)}</span></div>
    <div class="tprice"><b id="lp">${pf(m.price)}</b><span class="${cls(m.change24h)}">${pc(m.change24h)} · 24h</span><div class="mut" style="font-size:11.5px"><span style="color:var(--grn)">●</span> ${esc(t("liveL"))} · <span id="liveat">${new Date().toLocaleTimeString()}</span></div></div></div>
   <div class="lk">${links.map(k => `<a href="${esc(r.token.links[k])}" target="_blank" rel="noopener noreferrer">${LN[k]} ${ICON.ext}</a>`).join("")}</div>
   <div class="verdict"><div class="card vcard"><div class="vtop"><div class="vscore" style="color:${sc(v.score ?? 0)}">${v.score ?? "–"}</div><div class="vtxt"><span class="pill c-${esc(b.call)}">${esc(t("call")[b.call])}</span> <span class="mut" style="font-weight:600;font-size:12.5px">${esc(t("lvl")[v.level])} · ${esc(t("conf"))} ${v.confidence}%</span><small>${esc(t("say")[r.exit.state])}</small></div></div>
     <div class="note" style="margin:10px 0 0" title="${esc(t("coreSub"))}">${esc(t("core"))}: <b>${v.core_score ?? "–"}</b>${v.extra_effect ? ` · ${esc(t("extra"))}: <b class="${v.extra_effect < 0 ? "neg" : "mut"}">${v.extra_effect}</b>` : ""} <span class="mut">· ${esc(t("coreSub"))}</span></div>
     <ul class="lst">${b.why.map(x => `<li class="y">${esc(x[L])}</li>`).join("")}${b.risks.map(x => `<li class="n">${esc(x[L])}</li>`).join("")}</ul></div>
    <div class="kv"><div><small>${t("liq")}</small><b>${fmt(m.liquidity)}</b></div><div><small>${t("mcap")}</small><b>${fmt(m.mcap || m.fdv)}</b></div><div><small>${t("vol")}</small><b>${fmt(m.volume24h)}</b></div><div><small>${t("holders")}</small><b>${m.holders == null ? "–" : m.holders.toLocaleString()}</b></div><div><small>${t("top10")}</small><b>${m.top10_pct == null ? "–" : m.top10_pct.toFixed(1) + "%"}</b></div><div><small>${t("age")}</small><b>${age(m.age_h)}</b></div></div></div>
   <div class="tabs" id="tabs">${tabs.map(k => `<button data-k="${k}" class="${k === curTab ? "on" : ""}">${esc(t("tabs")[k])}</button>`).join("")}</div>
   <div id="tabbody">${({overview, wallets, holders, security, market}[curTab] || overview)(r)}</div>
   <div class="note">${esc(t("disc"))} ${esc((r.meta && r.meta.attribution) || "")}</div>`;
  $("#bk").onclick = () => { location.hash = "#/" };
  $("#tabs").onclick = e => { const x = e.target.closest("button"); if (x) setTab(x.dataset.k) };
  if (curTab === "overview") loadChart();
}
function loadChart() {
  const box = $("#chart"); if (!box) return; const p = cur.market.main_pool;
  if (!p || !ADDR.test(p)) { box.innerHTML = `<div class="load">${esc(t("nochart"))}</div>`; return }
  box.innerHTML = `<iframe title="GeckoTerminal chart" src="https://www.geckoterminal.com/solana/pools/${p}?embed=1&info=0&swaps=0&grayscale=0&light_chart=0&chart_type=price&resolution=1h" loading="lazy" allow="clipboard-write" allowfullscreen></iframe>`;
}
function meter(v, range, lo, hi, note) {
  const p = v == null ? 0 : Math.max(-1, Math.min(1, v / range));
  const st = p >= 0 ? `left:50%;width:${p * 50}%` : `left:${50 + p * 50}%;width:${-p * 50}%`;
  return `<div class="meter"><div class="mt"><span>◀ ${esc(lo)}</span><b class="${cls(v)}">${pc(v)}</b><span>${esc(hi)} ▶</span></div><div class="track"><i class="mid"></i><i class="fill ${p >= 0 ? "p" : "n"}" style="${st}"></i></div>${note ? `<div class="mn">${esc(note)}</div>` : ""}</div>`;
}
const sec = (title, body, sub) => `<div class="card sec"><h3>${esc(title)}</h3>${sub ? `<div class="sub">${esc(sub)}</div>` : ""}${body}</div>`;
const kvt = rows => `<table><tbody>${rows.filter(Boolean).map(([a, b_, c]) => `<tr><td>${esc(a)}</td><td class="num ${c || ""}">${b_}</td></tr>`).join("")}</tbody></table>`;
function spark(pts) {
  if (!pts || pts.length < 3) return `<div class="mut">${esc(t("none"))}</div>`;
  const ys = pts.map(p => p[1]), mn = Math.min(...ys), mx = Math.max(...ys), w = 600, h = 80;
  const xy = pts.map((p, i) => [i / (pts.length - 1) * w, h - 8 - (p[1] - mn) / ((mx - mn) || 1) * (h - 18)]);
  const d = xy.map((q, i) => `${i ? "L" : "M"}${q[0].toFixed(1)},${q[1].toFixed(1)}`).join("");
  return `<svg class="sp" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none"><path d="${d}L${w},${h}L0,${h}Z" fill="#14a34f" fill-opacity=".15"/><path d="${d}" fill="none" stroke="#4fd283" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>`;
}
const EXTRAS = ["GMGN", "onchain (Helius)"];
const srcLabel = s_ => EXTRAS.includes(s_) ? `${t("extra")}: ${s_}` : `CoinGecko · ${s_}`;
function overview(r) {
  const e = r.exit, v = r.verdict, col = p => p >= 65 ? "#2fb765" : p >= 40 ? "#e8a317" : "#e5483b";
  const pil = Object.entries(r.pillars).map(([k, p]) => { const d = t("P")[k] || [k, ""]; return `<div class="pil"><b>${esc(d[0])}</b><em style="color:${p.score == null ? "var(--mut)" : col(p.score)}">${p.score ?? "–"}</em><div class="d">${esc(d[1])}</div><div class="bar2"><i style="width:${p.score || 0}%;background:${p.score == null ? "#3a4a40" : col(p.score)}"></i></div></div>` }).join("");
  const reasons = v.blockers.map(x => `<li class="b">${esc(x[L])}</li>`).join("") + v.reasons.map(x => `<li class="${x.kind === "plus" ? "y" : "n"}">${esc(x.text[L])}<small>${esc(srcLabel(x.src))}</small></li>`).join("");
  return `<div class="card chart" id="chart" style="margin-bottom:12px"><div class="load">…</div></div>
   <div class="grid2">${sec(t("m_win"), meter(e.winner_net_pct, 30, t("m_sell"), t("m_buy"), t("m_note")) + `<div class="mt" style="margin-top:6px"><span>${esc(t("m_hold"))}</span></div>` + meter(e.holders_24h_pct, 20, t("m_less"), t("m_more")) + (r.smart.bot_profit_pct == null ? "" : `<div class="mn"><b>${r.smart.bot_profit_pct.toFixed(0)}%</b> ${esc(t("bots"))}</div>`))}
   ${sec(t("pillars"), pil)}</div>
   ${sec(t("reasons"), `<ul class="lst" style="margin:0">${reasons}</ul>`)}`;
}
function wallets(r) {
  const d = r.detail || {}, g = d.gmgn, out = [];
  if (g) {
    const sh = g.shares || {}, ct = g.counts || {};
    const colr = (x, bad, warn) => x >= bad ? "var(--red)" : x >= warn ? "var(--amb)" : "var(--grn)";
    const bars = [["bundler", 25, 10], ["sniper", 10, 3], ["insider", 5, 1], ["fresh", 25, 10], ["bot", 40, 20], ["dev_team", 5, 1], ["entrapment", 30, 15]].filter(([k]) => sh[k] != null).map(([k, bad, warn]) => `<div class="pil" title="${esc(t("tip_" + k))}"><b>${esc(t("sh_" + k))}</b><em style="color:${colr(sh[k], bad, warn)}">${sh[k].toFixed(1)}%</em><div class="d">${esc(t("tip_" + k))}</div><div class="bar2"><i style="width:${Math.min(100, sh[k])}%;background:${colr(sh[k], bad, warn)}"></i></div></div>`).join("");
    const cnt = `<div class="stats6" style="margin-bottom:0;margin-top:14px">${[["Smart", ct.smart], ["KOL", ct.kol], [t("sh_sniper"), ct.sniper], [t("sh_bundler"), ct.bundler >= 1000 ? "1000+" : ct.bundler], [t("sh_insider"), ct.insider], [t("sh_bot"), ct.bot]].map(([a, b_]) => `<div><small>${esc(a)}</small><b>${b_ || 0}</b></div>`).join("")}</div>`;
    out.push(`<div class="grid2">${sec(t("fx"), bars + cnt, t("fxsub"))}${(() => {
      const sm = (g.smart && g.smart.list) || [], hold = (g.smart.smart_holding || 0) + (g.smart.kol_holding || 0);
      const tb = sm.length ? `<div class="tw"><table><thead><tr><th>${esc(t("wal"))}</th><th></th><th class="num">${esc(t("bought"))}</th><th class="num">${esc(t("real"))}</th><th></th></tr></thead><tbody>${sm.slice(0, 14).map(x => `<tr><td class="mono"><a href="https://solscan.io/account/${esc(x.address)}" target="_blank" rel="noopener">${esc(short(x.address))}</a>${x.name ? ` <span class="mut">${esc(String(x.name).slice(0, 14))}</span>` : ""}</td><td>${x.kind === "kol" ? '<span class="bot">KOL</span>' : '<span class="bot g">smart</span>'}${x.bundler ? '<span class="bot">bundler</span>' : ""}${x.wash ? '<span class="bot r">wash</span>' : ""}</td><td class="num">${fmt(x.buy_usd)}</td><td class="num ${cls(x.realized)}">${fmt(x.realized)}</td><td class="num ${x.holding ? "pos" : "mut"}">${esc(x.holding ? t("hld") : t("sold"))}</td></tr>`).join("")}</tbody></table></div>` : `<div class="mut">${esc(t("nosm"))}</div>`;
      return sec(`${t("smart")} · ${hold} ${t("still")}`, tb)
    })()}</div>`);
    const dv = g.dev;
    if (dv) out.push(`<div class="grid2">${sec(t("crew"), kvt([[t("crn"), dv.created], [t("crm"), `${dv.migrated} (${dv.migrated_pct ?? "–"}%)`, (dv.migrated_pct || 0) < 10 ? "neg" : ""], [t("cra"), `${dv.alive_pct ?? "–"}%`, (dv.alive_pct || 0) < 10 ? "neg" : ""], [t("crb"), `${esc(dv.best_ath_symbol || "–")} ${dv.best_ath_usd ? fmt(dv.best_ath_usd) : ""}`], [t("crr"), `<b>${esc(t("rl")[dv.risk] || dv.risk)}</b>`, dv.risk === "high" ? "neg" : dv.risk === "low" ? "pos" : ""], g.creator_status && [t("cdev"), esc(t("cs")[g.creator_status] || g.creator_status), g.creator_status === "creator_close" ? "neg" : ""]]))}
      ${sec(t("recent"), `<table><tbody>${(dv.recent || []).map(x => `<tr><td>${esc(x.symbol || "?")}</td><td class="num">${fmt(x.mcap)}</td><td class="num ${x.migrated ? "pos" : "mut"}">${x.migrated ? esc(t("crm")) : "–"}</td><td class="num mut">${ago(x.ts)}</td></tr>`).join("")}</tbody></table>`)}</div>`);
  }
  const tr = `<div class="tw"><table><thead><tr><th>${esc(t("wal"))}</th><th class="num">${esc(t("pnl"))}</th><th class="num">${esc(t("trd"))}</th></tr></thead><tbody>${r.traders.slice(0, 12).map(x => `<tr><td class="mono"><a href="https://solscan.io/account/${esc(x.address)}" target="_blank" rel="noopener">${esc(short(x.address))}</a>${x.mm ? `<span class="bot" title="Top trader in ${x.tokens} tokens">${esc(t("mm"))} · ${x.tokens}</span>` : x.bot ? `<span class="bot">${esc(t("bot"))}</span>` : ""}</td><td class="num pos">${fmt(x.pnl)}</td><td class="num">${(x.buys + x.sells).toLocaleString()}</td></tr>`).join("")}</tbody></table></div>`;
  const rec = `<div class="tw"><table><thead><tr><th>${esc(t("type"))}</th><th class="num">${esc(t("usd"))}</th><th>${esc(t("wal"))}</th><th class="num"></th></tr></thead><tbody>${(d.recent || []).map(x => `<tr><td class="${x.kind === "buy" ? "pos" : "neg"}"><b>${esc(x.kind === "buy" ? t("buy") : t("sell"))}</b></td><td class="num">${fmt(x.usd)}</td><td class="mono"><a href="https://solscan.io/account/${esc(x.wallet)}" target="_blank" rel="noopener">${esc(short(x.wallet))}</a>${x.winner ? `<span class="bot g">${esc(t("tt"))}</span>` : ""}</td><td class="num mut">${ago(x.ts)}</td></tr>`).join("")}</tbody></table></div>`;
  out.push(`<div class="grid2">${sec(t("top"), tr)}${sec(t("latest"), rec)}</div>`);
  return out.join("");
}
function srcCmp(r) {
  const hs = (r.detail && r.detail.holders_by_source) || {}, a = hs.coingecko, b = hs.gmgn;
  if (a == null && b == null) return "";
  const diff = a && b && Math.abs(a - b) / Math.max(a, b) > .25;
  return `<div class="mn" style="margin-top:10px">${esc(t("srcHolders"))}: CoinGecko <b>${a == null ? "–" : a.toLocaleString()}</b> · GMGN <b>${b == null ? "–" : b.toLocaleString()}</b></div>${diff ? `<div class="mn" style="color:var(--amb)">${esc(t("srcDiff"))}</div>` : ""}`;
}
function holders(r) {
  const d = r.detail || {}, ds = d.dist || {};
  const seg = [["top_10", t("d1"), "#14a34f"], ["11_20", t("d2"), "#4fd283"], ["21_40", t("d3"), "#e8a317"], ["rest", t("d4"), "#3a4a40"]].filter(x => ds[x[0]] != null);
  const dist = seg.length ? `<div style="display:flex;height:12px;border-radius:99px;overflow:hidden;margin-bottom:10px">${seg.map(x => `<i style="width:${ds[x[0]]}%;background:${x[2]}"></i>`).join("")}</div><div class="mn" style="display:flex;gap:14px;flex-wrap:wrap">${seg.map(x => `<span><i style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${x[2]};margin-right:5px"></i>${esc(x[1])} ${ds[x[0]].toFixed(1)}%</span>`).join("")}</div>` : `<div class="mut">${esc(t("none"))}</div>`;
  const th = `<div class="tw"><table><thead><tr><th>${esc(t("rank"))}</th><th>${esc(t("lbl"))}</th><th class="num">${esc(t("share"))}</th><th class="num">${esc(t("usd"))}</th></tr></thead><tbody>${(d.holders_top || []).map(h => `<tr><td>${h.rank}</td><td class="mono"><a href="https://solscan.io/account/${esc(h.address)}" target="_blank" rel="noopener">${esc(short(h.address))}</a>${h.label ? `<span class="bot">${esc(h.label)}</span>` : ""}</td><td class="num">${h.pct == null ? "–" : h.pct.toFixed(2) + "%"}</td><td class="num">${fmt(h.usd)}</td></tr>`).join("")}</tbody></table></div>`;
  return `<div class="grid2">${sec(t("dist"), dist)}${sec(t("hch"), spark(r.holders_chart) + srcCmp(r) + `<div class="mn">${esc(t("holders"))}: <b>${r.market.holders == null ? "–" : r.market.holders.toLocaleString()}</b> · ${esc(pc(r.exit.holders_24h_pct))} 24h</div>`)}</div>${sec(t("topH"), th)}`;
}
function security(r) {
  const d = r.detail || {}, gt = d.gt || {}, parts = gt.parts || {}, au = d.auth || {}, ok = x => x === "no" || x === false;
  const gc = x => x >= 65 ? "#2fb765" : x >= 40 ? "#e8a317" : "#e5483b";
  const PN = {pool: "Pool", transaction: "Transactions", creation: "Age", info: "Info", holders: "Holders"};
  const gtb = `<div class="mn" style="margin:0 0 10px">${esc(t("gt"))}: <b style="color:${gc(gt.score || 0)}">${gt.score == null ? "–" : Math.round(gt.score)}/100</b>${gt.verified ? " ✓" : ""}</div>` + Object.entries(parts).map(([k, x]) => `<div class="pil"><b>${esc(PN[k] || k)}</b><em style="color:${gc(x)}">${Math.round(x)}</em><div class="bar2"><i style="width:${x}%;background:${gc(x)}"></i></div></div>`).join("");
  const basic = kvt([[t("mint"), ok(au.mint) ? esc(t("off")) : au.mint == null ? "–" : esc(t("on")), ok(au.mint) ? "pos" : "neg"], [t("freeze"), ok(au.freeze) ? esc(t("off")) : au.freeze == null ? "–" : esc(t("on")), ok(au.freeze) ? "pos" : "neg"], [t("dev"), d.dev && d.dev.pct != null ? d.dev.pct.toFixed(1) + "%" : "–"], d.launch && [t("launch"), d.launch.graduated ? esc(t("done")) : (d.launch.pct != null ? d.launch.pct.toFixed(0) + "%" : "–")]]);
  const c = d.chain;
  const chain = c ? sec(t("chain"), `<div class="mn" style="margin:0 0 8px;color:${c.agrees ? "var(--grn)" : "var(--amb)"}">${esc(c.agrees ? t("agree") : t("differ"))}</div>` + kvt([[t("prog"), esc(c.program || "–")], [t("mint"), c.mint_authority ? esc(t("on")) : esc(t("off")), c.mint_authority ? "neg" : "pos"], [t("freeze"), c.freeze_authority ? esc(t("on")) : esc(t("off")), c.freeze_authority ? "neg" : "pos"], [t("ext"), esc((c.extensions || []).join(", ") || t("none"))], c.transfer_fee_pct && [t("fee"), c.transfer_fee_pct + "%", "neg"], ...(c.risky || []).map(x => [esc(x), "", "neg"]), c.dev && [t("cdev"), `<a class="mono" href="https://solscan.io/account/${esc(c.dev.address)}" target="_blank" rel="noopener">${esc(short(c.dev.address))}</a>`], c.dev && [t("cbal"), c.dev.balance_pct == null ? "–" : c.dev.balance_pct.toFixed(2) + "%"], c.dev && [t("cout"), `${c.dev.sent_out_pct.toFixed(1)}% · ${c.dev.swaps_out} ${esc(t("cswap"))}${c.dev.capped ? " (100+ tx)" : ""}`, c.dev.sent_out_pct >= 20 ? "neg" : ""]])) : "";
  const g = d.gmgn, sc_ = g && g.security, yn = x => x == null ? t("unk") : x ? t("yes") : t("no");
  const gm = sc_ ? sec("GMGN", kvt([[t("lp"), `${sc_.lp_burn == null ? "–" : sc_.lp_burn.toFixed(0) + "%"} / ${sc_.lp_locked == null ? "–" : sc_.lp_locked.toFixed(0) + "%"}`, ((sc_.lp_burn || 0) >= 50 || (sc_.lp_locked || 0) >= 50) ? "pos" : "neg"], [t("tax"), `${sc_.buy_tax == null ? "–" : sc_.buy_tax + "%"} / ${sc_.sell_tax == null ? "–" : sc_.sell_tax + "%"}`], [t("hp"), yn(sc_.honeypot), sc_.honeypot ? "neg" : "pos"]])) : "";
  return `<div class="grid2">${sec(t("safe"), basic + `<div style="height:14px"></div>` + gtb)}<div style="display:grid;gap:12px;align-content:start">${chain}${gm}</div></div>`;
}
function tokenomics(r) {
  const k = (r.detail || {}).tokenomics || {};
  if (!k.source) return sec(t("tokT"), `<div class="mut">${esc(t("tkNone"))}</div>`, t("tokSub"));
  const cp = k.circ_pct, bar = cp == null ? "" : `<div style="display:flex;height:10px;border-radius:5px;overflow:hidden;background:var(--line,#2a2f2c);margin:6px 0 10px"><div style="width:${Math.min(100, cp).toFixed(1)}%;background:var(--ok,#3ecf8e)"></div></div><div style="display:flex;justify-content:space-between;font-size:12px"><span>${esc(t("tkCirc"))} ${cp.toFixed(1)}%</span><span>${esc(t("tkLock"))} ${(100 - Math.min(100, cp)).toFixed(1)}%</span></div>`;
  const rows = kvt([[t("circ"), k.circ == null ? "–" : num(k.circ)], [t("tot"), k.total == null ? "–" : num(k.total)], [t("mxs"), k.max == null ? "∞ / –" : num(k.max)],
    [t("mcap"), fmt(k.mcap)], [t("fdv"), fmt(k.fdv)], [t("fdvmc"), k.fdv_mcap == null ? "–" : k.fdv_mcap.toFixed(2) + "x", k.fdv_mcap > 3 ? "neg" : ""]]);
  return sec(t("tokT"), bar + rows, t("tokSub"));
}

function market(r) {
  const d = r.detail || {}, ch = d.changes || {}, c = d.coin;
  const chip = (k, x) => `<div><small>${k}</small><b class="${cls(x)}">${x == null ? "–" : pc(x, 1)}</b></div>`;
  const strip = `<div class="stats6">${chip("5m", ch.m5)}${chip("1h", ch.h1)}${chip("6h", ch.h6)}${chip("24h", ch.h24)}${c ? chip("7d", c.ch7d) + chip("30d", c.ch30d) : ""}</div>`;
  const W = {m5: "5m", h1: "1h", h6: "6h", h24: "24h"};
  const act = `<table><thead><tr><th>${esc(t("win"))}</th><th class="num">${esc(t("buys"))}</th><th class="num">${esc(t("sells"))}</th><th class="num">${esc(t("traders"))}</th><th class="num">${esc(t("vol"))}</th></tr></thead><tbody>${["m5", "h1", "h6", "h24"].map(k => { const a = (d.txn || {})[k] || {}; return `<tr><td>${W[k]}</td><td class="num pos">${a.buys ?? "–"}</td><td class="num neg">${a.sells ?? "–"}</td><td class="num">${a.traders ?? "–"}</td><td class="num">${fmt((d.vol || {})[k])}</td></tr>` }).join("")}</tbody></table>`;
  const cgl = c ? kvt([[t("rk"), "#" + (c.rank ?? "–")], [t("ath"), c.ath == null ? "–" : pf(c.ath)], [t("fromath"), c.ath_pct == null ? "–" : pc(c.ath_pct, 0), cls(c.ath_pct)], [t("circ"), c.circ == null ? "–" : num(c.circ)], [t("tot"), c.total == null ? "–" : num(c.total)], [t("watch"), c.watchlist ?? "–"]]) : `<div class="mut">${esc(t("nolist"))}</div>`;
  const rg = c && c.range30;
  const spark = rg && rg.spark && rg.spark.length > 2 ? (() => { const a = rg.spark, lo = Math.min(...a), hi = Math.max(...a), W = 240, H = 44; return `<svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" preserveAspectRatio="none"><polyline fill="none" stroke="var(--ok,#3ecf8e)" stroke-width="1.6" points="${a.map((v, i) => (i / (a.length - 1) * W).toFixed(1) + "," + (H - 3 - (v - lo) / ((hi - lo) || 1) * (H - 6)).toFixed(1)).join(" ")}"/></svg>` })() : "";
  const r30 = rg ? sec(t("r30"), spark + kvt([[t("r30lo"), pf(rg.lo)], [t("r30hi"), pf(rg.hi)], [t("fromath").replace(/ATH/i, "30d high"), pc(rg.from_hi_pct, 1), cls(rg.from_hi_pct)], [t("r30pos"), rg.pos_pct == null ? "–" : rg.pos_pct.toFixed(0) + "%"]]), "CoinGecko market_chart") : "";
  const pools = `<div class="tw"><table><thead><tr><th>${esc(t("dex"))}</th><th>${esc(t("pool"))}</th><th class="num">${esc(t("liq"))}</th><th class="num">${esc(t("vol"))}</th><th class="num">24h</th></tr></thead><tbody>${(d.pools || []).map(p => `<tr><td>${esc(p.dex || "–")}</td><td class="mono"><a href="https://www.geckoterminal.com/solana/pools/${esc(p.address)}" target="_blank" rel="noopener">${esc(p.name || short(p.address))}</a></td><td class="num">${fmt(p.liq)}</td><td class="num">${fmt(p.vol24)}</td><td class="num ${cls(p.h24)}">${pc(p.h24, 0)}</td></tr>`).join("")}</tbody></table></div>`;
  return strip + `<div class="grid2">${sec(t("act"), act)}${sec(t("cgl"), cgl)}</div>${tokenomics(r)}${r30}${sec(t("poolsT"), pools)}`;
}

/* ---------------- record + about ---------------- */
async function recordView() {
  $("#app").innerHTML = `<div class="ph"><h1>${esc(t("recT"))}</h1><p>${esc(t("recLead"))}</p></div><div class="card sec" id="rb"><div class="load">…</div></div>`;
  let BM; try { BM = await api("/api/benchmark") } catch (e) { return }
  if (!$("#rb")) return;
  let h = "", any = false;
  for (const [hz, g] of Object.entries(BM.horizons || {})) {
    if (!g.ALL.n) continue; any = true;
    const rows = [["BUY", g["BUY (worth buying today)"]], ["RISK", g["RISK (divergence + exiting)"]], ["ACC", g.ACCUMULATING], ["ALL", g.ALL]].filter(([, x]) => x && x.n);
    h += `<h3 style="margin-top:${h ? 20 : 0}px">${esc(hz)} ${esc(t("later"))}</h3><table><thead><tr><th>${esc(t("bgrp"))}</th><th class="num">${esc(t("bn"))}</th><th class="num">${esc(t("bbad"))}</th><th class="num">${esc(t("bvs"))}</th></tr></thead><tbody>${rows.map(([k, x]) => `<tr><td>${esc(t("g")[k])}</td><td class="num">${x.n}</td><td class="num"><b>${x.bad_pct}%</b></td><td class="num ${x.lift > 1.15 ? "neg" : x.lift < .85 ? "pos" : "mut"}">${x.lift == null ? "–" : "×" + x.lift.toFixed(2)}</td></tr>`).join("")}</tbody></table>`;
  }
  if (!any) h = `<div class="wait">${esc(t("bwait"))}</div>`;
  h += `<div class="note">${esc(t("bsince"))}: ${BM.started ? new Date(BM.started * 1000).toLocaleString() : "–"} · ${BM.snapshots} ${esc(t("bsnap"))} · ${BM.episodes} ${esc(t("bepi"))}</div>`;
  $("#rb").innerHTML = h;
}
function aboutView() {
  $("#app").innerHTML = `<div class="ph"><h1>${esc(t("aboutT"))}</h1></div><div class="about">${t("about").map(([a, b]) => `<div class="card"><h2>${esc(a)}</h2><p>${esc(b)}</p></div>`).join("")}<div class="note">${esc(t("aboutN"))}</div></div>`;
}

/* ---------------- market bar ---------------- */
async function loadMkt() {
  try {
    const m = await api("/api/market"); if (!m.ok) return; const sp = m.sol || {};
    $("#mkt").innerHTML = (sp.usd ? `<span>SOL <b>$${(+sp.usd).toFixed(2)}</b> <b class="${cls(sp.usd_24h_change)}">${pc(sp.usd_24h_change, 1)}</b></span>` : "") + (m.meme && m.meme.mcap ? `<span>${L === "id" ? "Meme Solana" : "Solana memes"} <b>${fmt(m.meme.mcap)}</b> <b class="${cls(m.meme.ch24)}">${pc(m.meme.ch24, 1)}</b></span>` : "") + (m.catalog ? `<span><b>${m.catalog.toLocaleString()}</b> ${L === "id" ? "token Solana di CoinGecko" : "Solana tokens on CoinGecko"}</span>` : "") + (m.trending && m.trending.length ? `<span class="tr"><span style="background:none;padding:0;color:var(--mut)">${L === "id" ? "Trending di Solana" : "Trending on Solana"}:</span>${m.trending.map(x => `<a href="#/token/${esc(x.address)}"><span>${esc(x.symbol || x.name)}</span></a>`).join("")}</span>` : "");
  } catch (e) {}
}
let tickN = 0;
async function tick() {
  if (document.hidden) return;
  tickN++;
  const h = location.hash.replace(/^#\/?/, "").split("/");
  try {
    if (h[0] === "token" && cur && cur.ok && cur.address === h[1]) {
      const d = await api("/api/live?addr=" + encodeURIComponent(h[1]));
      if (!d.ok || !cur || cur.address !== h[1]) return;
      if (d.live && d.live.price) { cur.market.price = d.live.price; const e = $("#lp"); if (e) e.textContent = pf(d.live.price) }
      if (d.trades && d.trades.length) { cur.detail.recent = d.trades; if (curTab === "wallets") $("#tabbody").innerHTML = wallets(cur) }
      const l = $("#liveat"); if (l) l.textContent = new Date(d.ts * 1000).toLocaleTimeString();
    } else if ((h[0] === "" || h[0] === undefined) && tickN % 2 === 0) {
      const rows = LS.rows.slice(0, 100); if (!rows.length) return;
      const d = await api("/api/prices?addrs=" + rows.map(x => x.address).join(","));
      if (!d.ok || !$("#lt")) return;
      document.querySelectorAll(".list tbody tr").forEach(tr => { const p = d.prices[tr.dataset.a]; if (p && p.price) { const c = tr.querySelector(".px"); if (c) c.textContent = pf(p.price); const o = ROW[tr.dataset.a]; if (o) o.price = p.price }
        if (p) { const l = tr.querySelector(".lq"), m = tr.querySelector(".mc"); if (l && p.liq) l.textContent = fmt(p.liq); if (m && p.mcap && m.textContent.trim() === fmt(null)) m.textContent = fmt(p.mcap) } });
    }
  } catch (e) {}
}
applyText(); route(); loadMkt(); setInterval(loadMkt, 300000); setInterval(tick, 15000);
