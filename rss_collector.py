import time, requests
import feedparser
import pandas as pd

def check_feed(url: str, timeout: float = 5.0) -> bool:
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent":"Mozilla/5.0"})
        return r.status_code == 200
    except Exception:
        return False

def parse_feeds(feed_urls, country_name: str) -> pd.DataFrame:
    rows = []
    for url in feed_urls:
        ok = check_feed(url)
        if not ok:
            rows.append({
                "country": country_name,
                "source": url,
                "title": f"⚠️ Feed not reachable",
                "link": url,
                "published": "",
                "summary": ""
            })
            continue
        try:
            parsed = feedparser.parse(url)
            feed_title = parsed.feed.get("title", url)
            for entry in parsed.entries[:100]:
                rows.append({
                    "country": country_name,
                    "source": feed_title,
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "published": entry.get("published", ""),
                    "summary": entry.get("summary", "")
                })
        except Exception as e:
            rows.append({
                "country": country_name,
                "source": url,
                "title": f"ERROR: {e}",
                "link": url,
                "published": "",
                "summary": ""
            })
        time.sleep(0.05)
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.drop_duplicates(subset=["title","source"], keep="first")
    return df
