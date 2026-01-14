import requests
from typing import Optional, Dict, Any, List
from functools import lru_cache

SEC_TICKER_CIK_URL = "https://www.sec.gov/files/company_tickers.json"
SEC_SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik10}.json"

HEADERS = {
    # SEC requests a descriptive UA; change contact email if you like.
    "User-Agent": "premarket-watchlist/1.0 (contact: you@example.com)",
    "Accept-Encoding": "gzip, deflate",
}

@lru_cache(maxsize=1)
def load_ticker_cik_map() -> Dict[str, str]:
    r = requests.get(SEC_TICKER_CIK_URL, headers=HEADERS, timeout=30)
    r.raise_for_status()
    data = r.json()
    out = {}
    for _, row in data.items():
        out[row["ticker"].upper()] = str(row["cik_str"]).zfill(10)
    return out

def get_recent_filings(ticker: str, forms: Optional[List[str]] = None, max_items: int = 20) -> List[Dict[str, Any]]:
    ticker = ticker.upper()
    cik10 = load_ticker_cik_map().get(ticker)
    if not cik10:
        return []

    url = SEC_SUBMISSIONS_URL.format(cik10=cik10)
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    data = r.json()

    recent = data.get("filings", {}).get("recent", {})
    if not recent:
        return []

    keys = list(recent.keys())
    forms_list = recent.get("form", []) or []
    n = min(len(forms_list), max_items)

    items = []
    for i in range(n):
        item = {k: (recent.get(k, [None]*n)[i] if isinstance(recent.get(k), list) else None) for k in keys}
        items.append(item)

    if forms:
        want = {f.upper() for f in forms}
        items = [x for x in items if str(x.get("form", "")).upper() in want]

    return items
