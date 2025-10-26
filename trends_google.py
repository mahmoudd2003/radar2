import json
import pandas as pd
from pytrends.request import TrendReq

def load_geo_map(path="trends_geo.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def trending_searches(country_name: str, geo_map: dict) -> pd.DataFrame:
    code = geo_map.get(country_name, None)
    if not code:
        return pd.DataFrame(columns=["query","geo","country"])
    pytrends = TrendReq(hl=f"ar-{code}", tz=180)
    try:
        df = pytrends.trending_searches(pn=code)
        df.columns = ["query"]
        df["geo"] = code
        df["country"] = country_name
        return df
    except Exception:
        return pd.DataFrame(columns=["query","geo","country"])
