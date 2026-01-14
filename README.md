# US Pre‑Market Low‑Cap Momentum Watchlist Generator (UK‑time workflow)

This project builds a **daily pre‑market watchlist** using the pipeline you described:

1) **Screen** US stocks with:
   - Price $1–$10
   - Market cap < $300M
   - Relative volume > 5x  
2) **Catalyst check** (today or late yesterday):
   - Official **SEC filings** (8‑K, etc.) via SEC EDGAR
   - (Optional) **company news/press releases** via a news API (Finnhub) if you add a key  
3) **Filter**: keep only **clear, significant positive catalysts**  
4) **StockTwits**: message volume + bullish sentiment  
5) **X (Twitter)**: scanner mentions + early dissemination (requires API access)  
6) **Gap**: compare yesterday close vs current pre‑market/last trade  
7) Output final **ranked watchlist** (CSV + JSON + HTML)

> ⚠️ Notes / disclaimers  
- Not financial advice.
- Finviz has no official API; we scrape their public screener table (may break if layout changes).
- “Pre‑market price” depends on your market data provider. Polygon “last trade” usually reflects pre‑market if available.

---

## Quick start

### 1) Install
```bash
cd premarket_watchlist
python -m venv .venv
source .venv/bin/activate  # mac/linux
# .venv\Scripts\activate   # windows
pip install -r requirements.txt
```

### 2) Configure API keys
Copy `.env.example` to `.env` and fill any keys you have:
```bash
cp .env.example .env
```

You can run without keys, but you’ll only get:
- Screener results (Finviz scrape)
- SEC filings (free)
- StockTwits (free)

For best results add:
- Polygon (prices + gap)
- X/Twitter bearer token (scanner mentions)
- Finnhub (news/catalysts)

### 3) Run
```bash
python run_watchlist.py --date 2026-01-14 --uk-open "14:30" --entry-check "14:45"
# or
python run_watchlist.py --date today
```

Outputs go to `outputs/`:
- `watchlist_YYYYMMDD.csv`
- `watchlist_YYYYMMDD.json`
- `watchlist_YYYYMMDD.html`

---

## Daily schedule (UK time)

Run at **14:25 UK** so the list is ready for **14:30** open + **14:45** entry check.

### macOS / Linux (cron)
```bash
crontab -e
```
Add:
```cron
25 14 * * 1-5  cd /path/to/premarket_watchlist && /path/to/.venv/bin/python run_watchlist.py --date today >> logs/run.log 2>&1
```

### Windows Task Scheduler
Create a basic task:
- Trigger: Daily, Mon–Fri, 14:25
- Action: Start a program
  - Program: `C:\path\to\python.exe`
  - Args: `C:\path\to\premarket_watchlist\run_watchlist.py --date today`
  - Start in: `C:\path\to\premarket_watchlist`

---

## Tuning

Edit `settings.py`:
- `gap_min_pct`
- StockTwits thresholds
- keyword rules for “positive catalyst”
- scoring weights

---

## Data sources
- **Finviz**: initial filter set (scraped HTML table)
- **SEC EDGAR**: filings (free)
- **StockTwits**: message volume & bullish ratio (free)
- **X/Twitter**: scanner hits (requires bearer token)
- **Polygon**: prev close + last trade (recommended)
