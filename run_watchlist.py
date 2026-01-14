import os
import pandas as pd
from dotenv import load_dotenv
import datetime as dt
import argparse

from settings import Thresholds, FINVIZ_FILTERS
from utils import parse_date_arg, iso_date, yyyymmdd
from finviz import fetch_screener
from sec_edgar import get_recent_filings
from news import finnhub_company_news, pick_best_catalyst
from social import stocktwits_metrics, twitter_recent_hits
from prices import polygon_prev_close, polygon_last_trade, gap_pct
from report import to_html

def score_row(gap, relvol, st_ratio, tw_hits, th: Thresholds):
    gap_s = min(max((gap or 0) / 30.0, 0), 1)
    rel_s = min(max((relvol or 0) / 10.0, 0), 1)
    st_s  = min(max((st_ratio or 0), 0), 1)
    tw_s  = min(max((tw_hits or 0) / 10.0, 0), 1)
    return (th.w_gap * gap_s) + (th.w_relvol * rel_s) + (th.w_stocktwits * st_s) + (th.w_twitter * tw_s)

def main():
    load_dotenv()

    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="today", help="YYYY-MM-DD or 'today'")
    ap.add_argument("--uk-open", default="14:30")
    ap.add_argument("--entry-check", default="14:45")
    ap.add_argument("--max", type=int, default=80, help="max screener rows to fetch")
    args = ap.parse_args()

    th = Thresholds()
    day = parse_date_arg(args.date)
    d_from = iso_date(day - dt.timedelta(days=1))
    d_to = iso_date(day)

    polygon_key = (os.getenv("POLYGON_API_KEY") or "").strip()
    finnhub_key = (os.getenv("FINNHUB_API_KEY") or "").strip()
    twitter_bearer = (os.getenv("TWITTER_BEARER_TOKEN") or "").strip()

    handles = (os.getenv("SCANNER_HANDLES") or "").strip()
    scanner_handles = [h.strip().lstrip("@") for h in handles.split(",") if h.strip()] if handles else []

    # (1) Screener
    df = fetch_screener(FINVIZ_FILTERS, max_rows=args.max)
    if df.empty:
        print("No screener results (Finviz blocked/layout changed).")
        return

    # Re-check numeric constraints
    df = df[(df["Price"] >= th.price_min) & (df["Price"] <= th.price_max)]
    df = df[(df["Market Cap ($M)"] <= th.market_cap_max_m)]
    df = df[(df["Rel Volume"] >= th.relvol_min)]

    rows = []
    for _, r in df.iterrows():
        t = str(r["Ticker"]).upper()

        # (2) SEC filings (8-K)
        filings = get_recent_filings(t, forms=["8-K"], max_items=15)

        # optional: news
        news_items = finnhub_company_news(t, finnhub_key, d_from, d_to)

        # (3) Catalyst filter
        catalyst = pick_best_catalyst(filings, news_items)
        if th.require_positive_catalyst and catalyst is None:
            continue

        # (4) StockTwits
        st = stocktwits_metrics(t)

        # (5) X/Twitter
        tw = twitter_recent_hits(t, twitter_bearer, scanner_handles=scanner_handles, max_results=50)

        # (6) Gap
        prev = polygon_prev_close(t, polygon_key)
        last = polygon_last_trade(t, polygon_key)
        gap = gap_pct(prev, last)

        if gap is not None and gap < th.gap_min_pct:
            continue

        score = score_row(gap, r["Rel Volume"], st["bullish_ratio"], tw.get("scanner_hits", 0), th)

        rows.append({
            "Ticker": t,
            "Price": float(r["Price"]),
            "MktCap($M)": float(r["Market Cap ($M)"]),
            "RelVol": float(r["Rel Volume"]),
            "Chg%": float(r["Change %"]) if pd.notna(r["Change %"]) else None,
            "PrevClose": prev,
            "PreMkt/Last": last,
            "Gap%": gap,
            "Catalyst": catalyst.get("headline") if catalyst else "",
            "CatalystScore": catalyst.get("score") if catalyst else 0,
            "ST_msgs": int(st["message_count"]),
            "ST_bull_ratio": round(float(st["bullish_ratio"]), 2),
            "X_scanner_hits": int(tw.get("scanner_hits", 0)),
            "Score": round(float(score), 3),
        })

    if not rows:
        print("No symbols passed catalyst + gap filters.")
        return

    out = pd.DataFrame(rows)

    # Social filters
    out = out[(out["ST_msgs"] >= th.stocktwits_min_msgs) & (out["ST_bull_ratio"] >= th.stocktwits_bullish_ratio_min)]
    if twitter_bearer:
        out = out[(out["X_scanner_hits"] >= th.twitter_min_hits)]

    if out.empty:
        print("No symbols passed social filters.")
        return

    out = out.sort_values(["Score", "Gap%", "RelVol"], ascending=[False, False, False]).reset_index(drop=True)

    os.makedirs("outputs", exist_ok=True)
    tag = yyyymmdd(day)
    csv_path = f"outputs/watchlist_{tag}.csv"
    json_path = f"outputs/watchlist_{tag}.json"
    html_path = f"outputs/watchlist_{tag}.html"

    out.to_csv(csv_path, index=False)
    out.to_json(json_path, orient="records", indent=2)

    meta = {
        "date": day.isoformat(),
        "uk_open": args.uk_open,
        "entry_check": args.entry_check,
        "generated": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(to_html(out, meta))

    print(f"Saved: {csv_path}")
    print(f"Saved: {json_path}")
    print(f"Saved: {html_path}")

if __name__ == "__main__":
    main()
