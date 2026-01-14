import requests
from typing import List, Dict, Any, Optional
from settings import POSITIVE_KEYWORDS, NEGATIVE_KEYWORDS

def keyword_score(text: str) -> int:
    t = (text or "").lower()
    pos = sum(1 for k in POSITIVE_KEYWORDS if k in t)
    neg = sum(1 for k in NEGATIVE_KEYWORDS if k in t)
    return pos - neg

def finnhub_company_news(symbol: str, api_key: str, date_from: str, date_to: str) -> List[Dict[str, Any]]:
    if not api_key:
        return []
    url = "https://finnhub.io/api/v1/company-news"
    r = requests.get(url, params={"symbol": symbol, "from": date_from, "to": date_to, "token": api_key}, timeout=30)
    if r.status_code != 200:
        return []
    return r.json() or []

def summarize_catalyst_from_sec(filings: List[Dict[str, Any]]) -> Optional[str]:
    if not filings:
        return None
    f0 = filings[0]
    form = f0.get("form")
    date = f0.get("filingDate") or f0.get("reportDate")
    acc = f0.get("accessionNumber")
    desc = f"{form} filed {date} (accession {acc})"

    form_u = str(form or "").upper()
    if form_u.startswith("S-") or form_u in {"424B5", "424B3", "424B2"}:
        return f"⚠️ Possible offering/dilution: {desc}"
    return f"SEC catalyst: {desc}"

def pick_best_catalyst(sec_filings, news_items) -> Optional[Dict[str, Any]]:
    best = None
    best_score = -999

    for n in news_items or []:
        headline = n.get("headline") or n.get("title") or ""
        summary = n.get("summary") or n.get("description") or ""
        txt = f"{headline}. {summary}"
        sc = keyword_score(txt)
        if sc > best_score:
            best_score = sc
            best = {
                "source": n.get("source") or "news",
                "time": n.get("datetime") or n.get("published") or "",
                "headline": headline,
                "summary": summary,
                "score": sc,
            }

    if best and best_score >= 2:
        return best

    # fallback to SEC
    sec_note = summarize_catalyst_from_sec(sec_filings or [])
    if sec_note:
        return {"source": "SEC", "headline": sec_note, "summary": "", "score": 1}

    return None
