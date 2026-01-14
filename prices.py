import requests
from typing import Optional

def polygon_prev_close(ticker: str, api_key: str) -> Optional[float]:
    if not api_key:
        return None
    url = f"https://api.polygon.io/v2/aggs/ticker/{ticker}/prev"
    r = requests.get(url, params={"adjusted": "true", "apiKey": api_key}, timeout=30)
    if r.status_code != 200:
        return None
    js = r.json()
    res = js.get("results") or []
    if not res:
        return None
    return float(res[0].get("c"))

def polygon_last_trade(ticker: str, api_key: str) -> Optional[float]:
    if not api_key:
        return None
    url = f"https://api.polygon.io/v2/last/trade/{ticker}"
    r = requests.get(url, params={"apiKey": api_key}, timeout=30)
    if r.status_code != 200:
        return None
    js = r.json()
    last = js.get("results") or {}
    p = last.get("p")
    return float(p) if p is not None else None

def gap_pct(prev_close: Optional[float], last: Optional[float]) -> Optional[float]:
    if prev_close is None or last is None or prev_close == 0:
        return None
    return (last - prev_close) / prev_close * 100.0
