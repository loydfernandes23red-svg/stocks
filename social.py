import requests
from typing import Dict, Any, List, Optional

def stocktwits_metrics(ticker: str) -> Dict[str, Any]:
    url = f"https://api.stocktwits.com/api/2/streams/symbol/{ticker}.json"
    r = requests.get(url, timeout=30)
    if r.status_code != 200:
        return {"message_count": 0, "bullish_count": 0, "bearish_count": 0, "bullish_ratio": 0.0}

    data = r.json()
    msgs = data.get("messages", []) or []
    bull = 0
    bear = 0
    for m in msgs:
        body = (m.get("body") or "").lower()
        if "#bullish" in body or "bullish" in body:
            bull += 1
        if "#bearish" in body or "bearish" in body:
            bear += 1
    total = len(msgs)
    ratio = (bull / total) if total else 0.0
    return {"message_count": total, "bullish_count": bull, "bearish_count": bear, "bullish_ratio": ratio}

def twitter_recent_hits(ticker: str, bearer_token: str, scanner_handles: Optional[List[str]] = None, max_results: int = 50) -> Dict[str, Any]:
    if not bearer_token:
        return {"tweet_count": 0, "scanner_hits": 0}

    headers = {"Authorization": f"Bearer {bearer_token}"}
    q = f'(${ticker} OR {ticker}) lang:en -is:retweet'
    if scanner_handles:
        handle_clause = " OR ".join([f"from:{h}" for h in scanner_handles if h])
        q = f"({q}) ({handle_clause})"

    url = "https://api.twitter.com/2/tweets/search/recent"
    params = {"query": q, "max_results": min(max_results, 100), "tweet.fields": "created_at,author_id"}
    r = requests.get(url, headers=headers, params=params, timeout=30)
    if r.status_code != 200:
        return {"tweet_count": 0, "scanner_hits": 0}

    js = r.json()
    tweets = js.get("data", []) or []
    if scanner_handles:
        return {"tweet_count": len(tweets), "scanner_hits": len(tweets)}
    return {"tweet_count": len(tweets), "scanner_hits": 0}
