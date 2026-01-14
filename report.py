import pandas as pd
from jinja2 import Template

HTML_TEMPLATE = """<!doctype html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>Pre‑Market Watchlist</title>
  <style>
    body { font-family: -apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Helvetica,Arial,sans-serif; padding: 18px; }
    h1 { margin: 0 0 6px 0; }
    .meta { color: #555; margin-bottom: 14px; }
    table { border-collapse: collapse; width: 100%; font-size: 13px; }
    th, td { border: 1px solid #ddd; padding: 8px; vertical-align: top; }
    th { background: #f6f6f6; position: sticky; top: 0; }
    .small { color:#666; font-size:12px; }
  </style>
</head>
<body>
  <h1>Pre‑Market Watchlist ({{ date }})</h1>
  <div class="meta">
    UK open: {{ uk_open }} · Entry check: {{ entry_check }} · Generated: {{ generated }}
  </div>
  {{ table_html | safe }}
  <p class="small">
    Automated heuristic-based scan. Verify catalysts, float, spreads, halts, and liquidity before trading.
  </p>
</body>
</html>"""


def to_html(df: pd.DataFrame, meta: dict) -> str:
    table_html = df.to_html(index=False, escape=True)
    tpl = Template(HTML_TEMPLATE)
    return tpl.render(table_html=table_html, **meta)
