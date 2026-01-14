from dataclasses import dataclass
from typing import List

@dataclass
class Thresholds:
    # Screener thresholds
    price_min: float = 1.0
    price_max: float = 10.0
    market_cap_max_m: float = 300.0   # $M
    relvol_min: float = 5.0

    # Catalyst filtering
    require_positive_catalyst: bool = True

    # Gap filtering (percent)
    gap_min_pct: float = 8.0

    # StockTwits sentiment thresholds
    stocktwits_min_msgs: int = 15
    stocktwits_bullish_ratio_min: float = 0.60

    # X (Twitter) thresholds (scanner hits)
    twitter_min_hits: int = 2

    # Scoring weights (tune to taste)
    w_gap: float = 0.40
    w_relvol: float = 0.25
    w_stocktwits: float = 0.20
    w_twitter: float = 0.15

POSITIVE_KEYWORDS: List[str] = [
    "fda", "approved", "clearance", "fast track", "breakthrough designation",
    "partnership", "collaboration", "license agreement", "strategic", "acquisition", "merger",
    "earnings", "guidance raised", "revenue beat", "profit", "financing closed",
    "settlement", "dismissed", "resolved",
]

NEGATIVE_KEYWORDS: List[str] = [
    "offering", "dilution", "warrant", "s-3", "atm", "bankruptcy", "liquidation",
    "going concern", "delisting", "reverse split", "lawsuit", "investigation",
]

# Finviz filters (cap_smallunder ~ < $300M)
FINVIZ_FILTERS = [
    "sh_price_o1",     # price over $1
    "sh_price_u10",    # price under $10
    "cap_smallunder",  # market cap under $300M
    "sh_relvol_o5",    # relative volume over 5
]
