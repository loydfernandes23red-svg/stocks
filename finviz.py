import pandas as pd
import requests
from typing import List

FINVIZ_SCREENER_URL = "https://finviz.com/screener.ashx"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
    )
}

def fetch_screener(filters: List[str], max_rows: int = 100) -> pd.DataFrame:
    '''
    Scrape Finviz screener results table (public HTML).
    Returns a DataFrame with normalized numeric columns.
    '''
    f = ",".join(filters)
    params = {"v": "111", "f": f, "r": "1"}
    pages = []
    start = 1

    while start <= max_rows:
        params["r"] = str(start)
        resp = requests.get(FINVIZ_SCREENER_URL, params=params, headers=HEADERS, timeout=30)
        resp.raise_for_status()

        tables = pd.read_html(resp.text)
        main = None
        for t in tables:
            cols = [str(c).lower() for c in t.columns]
            if "ticker" in cols and "price" in cols:
                main = t
                break
        if main is None or main.empty:
            break

        main.columns = [str(c).strip() for c in main.columns]
        if "No." in main.columns:
            main = main.drop(columns=["No."])

        pages.append(main)
        start += 20  # Finviz pages are usually 20 rows

    if not pages:
        return pd.DataFrame()

    df = pd.concat(pages, ignore_index=True)

    keep = [c for c in df.columns if c in [
        "Ticker", "Company", "Sector", "Industry", "Country",
        "Market Cap", "Price", "Volume", "Rel Volume", "Change"
    ]]
    df = df[keep].copy()

    def mc_to_m(s: str) -> float:
        s = str(s).strip().upper()
        if s.endswith("B"):
            return float(s[:-1]) * 1000.0
        if s.endswith("M"):
            return float(s[:-1])
        return float("nan")

    df["Market Cap ($M)"] = df["Market Cap"].map(mc_to_m)
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
    df["Rel Volume"] = pd.to_numeric(df["Rel Volume"], errors="coerce")
    df["Change %"] = (
        df["Change"].astype(str).str.replace("%", "", regex=False)
        .pipe(pd.to_numeric, errors="coerce")
    )
    return df
