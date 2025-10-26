import os, json, time
import pandas as pd
import streamlit as st
from datetime import datetime, timezone
from rss_collector import parse_feeds
from trend_detector import rank_news, top_keywords_from_titles
from trends_google import load_geo_map, trending_searches

st.set_page_config(layout="wide")

COUNTRIES_FILE = "countries.json"
GEO_FILE = "trends_geo.json"

def load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default if default is not None else {}

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if "news_df" not in st.session_state:
    st.session_state["news_df"] = pd.DataFrame()
if "last_updated" not in st.session_state:
    st.session_state["last_updated"] = None
if "auto_enabled" not in st.session_state:
    st.session_state["auto_enabled"] = False

rss_sources = load_json(COUNTRIES_FILE, {})
geo_map = load_json(GEO_FILE, {})

st.sidebar.button("🔄 Update Now", key="update_now")
st.sidebar.write("🕒 Last Updated:", st.session_state["last_updated"] or "-")

countries = list(rss_sources.keys())
selected = st.sidebar.multiselect("🌍 Countries to monitor", countries, default=countries)

st.sidebar.checkbox("Enable hourly auto-refresh (UTC)", key="auto_enabled")

with st.sidebar.expander("🛠️ Edit Feeds", expanded=False):
    if countries:
        sel_country = st.selectbox("Select country", countries, key="sel_country_edit")
        feeds_text = st.text_area("Edit RSS feeds (one per line):", "\n".join(rss_sources.get(sel_country, [])))
        cols = st.columns(2)
        if cols[0].button("Save Changes"):
            rss_sources[sel_country] = [u.strip() for u in feeds_text.splitlines() if u.strip()]
            save_json(COUNTRIES_FILE, rss_sources)
            st.success(f"Feeds updated for {sel_country}")
        if cols[1].button("🗑️ Delete Country"):
            del rss_sources[sel_country]
            save_json(COUNTRIES_FILE, rss_sources)
            st.success(f"{sel_country} deleted")
    else:
        st.info("No countries yet. Add a new one below.")

    st.markdown("---")
    st.subheader("➕ Add New Country")
    new_country = st.text_input("Country name:")
    new_feeds_text = st.text_area("RSS feeds (one per line):", key="new_feeds")
    if st.button("Add Country"):
        if new_country and new_feeds_text.strip():
            rss_sources[new_country] = [u.strip() for u in new_feeds_text.splitlines() if u.strip()]
            save_json(COUNTRIES_FILE, rss_sources)
            st.success(f"{new_country} added successfully ✅")
        else:
            st.warning("Please provide a country name and at least one feed.")

with st.sidebar.expander("🌐 Google Trends mapping", expanded=False):
    st.caption("Automatically used when available. Edit or add ISO-2 codes if missing.")
    all_c = list(rss_sources.keys())
    if all_c:
        sel_geo_country = st.selectbox("Country", all_c, key="sel_geo_country")
        current_code = geo_map.get(sel_geo_country, "")
        new_code = st.text_input("ISO-2 code (e.g., SA, EG, AE, JO)", value=current_code or "")
        gcols = st.columns(2)
        if gcols[0].button("Save Geo Code"):
            if new_code and len(new_code) in (2,):
                geo_map[sel_geo_country] = new_code.upper()
                save_json(GEO_FILE, geo_map)
                st.success(f"Geo code saved for {sel_geo_country}: {new_code.upper()}")
            else:
                st.warning("Enter a valid ISO-2 code, e.g. SA, EG, AE, JO.")
        if gcols[1].button("🗑️ Remove Geo Code"):
            if sel_geo_country in geo_map:
                del geo_map[sel_geo_country]
                save_json(GEO_FILE, geo_map)
                st.success(f"Geo code removed for {sel_geo_country}")
    else:
        st.info("Add a country first.")

def run_collect(selected_countries):
    frames = []
    for c in selected_countries:
        feeds = rss_sources.get(c, [])
        if not feeds:
            continue
        df = parse_feeds(feeds, country_name=c)
        frames.append(df)
    if frames:
        news = pd.concat(frames, ignore_index=True)
    else:
        news = pd.DataFrame(columns=["country","source","title","link","published","summary"])
    news = rank_news(news)
    st.session_state["news_df"] = news
    st.session_state["last_updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

if st.session_state.get("update_now"):
    run_collect(selected)

import pandas as pd
left, right = st.columns([2,1])

with left:
    st.subheader("🔥 أعلى العناوين (Top Scored News)")
    base_df = st.session_state["news_df"]
    cols = ["country","source","title","link","score","published"] if not base_df.empty else ["country","source","title","link","score","published"]
    st.dataframe(
        base_df[cols] if not base_df.empty else pd.DataFrame(columns=cols),
        use_container_width=True, height=520
    )
    st.markdown("---")
    st.subheader("Top Keywords (آخر ساعة تقريبًا)")
    kw_df = top_keywords_from_titles(base_df)
    st.dataframe(kw_df, use_container_width=True, height=240)

with right:
    st.subheader("📈 Google Trends")
    for c in selected:
        code = geo_map.get(c, None)
        if not code:
            st.info(f"No Trends geo code for **{c}**. Add one in sidebar → Google Trends mapping.")
            continue
        tdf = trending_searches(c, geo_map)
        if not tdf.empty:
            st.markdown(f"**{c} ({code})**")
            st.write("\n".join([f"• {q}" for q in tdf['query'].head(10).tolist()]))
        else:
            st.markdown(f"**{c} ({code})**")
            st.caption("No data returned at the moment.")
