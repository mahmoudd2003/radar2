import re
import pandas as pd
from collections import Counter

KEYWORDS = [
    "عاجل","وفاة","إطلاق","مشروع","افتتاح","قرار","موسم","ترند",
    "المنتخب","مباراة","استثمار","اكتتاب","نيوم","القدية","الحرم",
    "مهرجان","حفلة","زيادة","انخفاض","الدولار","الذهب"
]

def score_title(title: str) -> int:
    score = 0
    t = title or ""
    for kw in KEYWORDS:
        if kw in t:
            score += 10
    if re.search(r"\b\d{2,}\b", t):
        score += 3
    if any(w in t for w in ["عاجل","الآن","تفاصيل"]):
        score += 2
    return score

def rank_news(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    out["score"] = out["title"].apply(score_title)
    out = out.sort_values(["score"], ascending=False)
    return out

def top_keywords_from_titles(df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["keyword","count"])
    text = " ".join([str(x) for x in df["title"].tolist()])
    cand = []
    for kw in KEYWORDS:
        c = text.count(kw)
        if c>0:
            cand.append((kw, c))
    cand.sort(key=lambda x: x[1], reverse=True)
    data = cand[:top_n]
    return pd.DataFrame(data, columns=["keyword","count"])
