import datetime as dt

def parse_date_arg(date_str: str) -> dt.date:
    if str(date_str).lower() == "today":
        return dt.date.today()
    return dt.datetime.strptime(date_str, "%Y-%m-%d").date()

def iso_date(d: dt.date) -> str:
    return d.strftime("%Y-%m-%d")

def yyyymmdd(d: dt.date) -> str:
    return d.strftime("%Y%m%d")
