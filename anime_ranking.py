import streamlit as st
import requests
import pandas as pd
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# 1. App Configuration
try:
    st.set_page_config(
        page_title="AniList Portal", 
        page_icon="🏆", 
        layout="centered", 
        initial_sidebar_state="collapsed"
    )
except Exception:
    pass

count = st_autorefresh(interval=21600000, limit=1000, key="anime_sync_loop")

st.markdown("""
    <style>
    .main .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }
    h1 { font-size: 1.8rem !important; text-align: center; }
    </style>
""", unsafe_allow_html=True)

st.title("🏆 Live Seasonal Rankings")
st.caption(f"Persistent Server Pipeline • Sync Cycles: {count}")

# Dynamic Season Resolver
def get_current_season():
    now = datetime.now()
    month = now.month
    year = now.year
    if month in [12, 1, 2]:
        return "WINTER", year if month != 12 else year + 1
    elif month in [3, 4, 5]:
        return "SPRING", year
    elif month in [6, 7, 8]:
        return "SUMMER", year
    else:
        return "FALL", year

# 2. Cached Network Query
@st.cache_data(ttl=21600)
def fetch_anilist_data():
    url = "https://graphql.anilist.co"
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "StreamlitAnimeApp/1.0"
    }
    
    query = """
    query ($season: MediaSeason, $seasonYear: Int) {
      Page(page: 1, perPage: 15) {
        media(season: $season, seasonYear: $seasonYear, type: ANIME, sort: SCORE_DESC) {
          id
          title { english romaji }
          averageScore
          coverImage { large }
          siteUrl
        }
      }
    }
    """
    
    season, year = get_current_season()
    variables = {"season": season, "seasonYear": year}
    
    try:
        response = requests.post(
            url, 
            json={"query": query, "variables": variables}, 
            headers=headers, 
            timeout=10
        )
        response.raise_for_status()
        
        data = response.json()
        entries = data.get('data', {}).get('Page', {}).get('media', [])
        
        if not entries:
            return pd.DataFrame()

        return pd.DataFrame([{
            "Rank": i + 1,
            "Title": x['title']['english'] or x['title']['romaji'] or "Unknown Title",
            "Score": f"{x['averageScore']}%" if x.get('averageScore') else "N/A",
            "Image": x['coverImage']['large'],
            "Link": x['siteUrl']
        } for i, x in enumerate(entries)])
        
    except requests.exceptions.RequestException as e:
        st.error(f"AniList API Connection Error: {e}")
        return pd.DataFrame()

anime_data = fetch_anilist_data()

# 3. Responsive Web UI Render Matrix
if not anime_data.empty:
    for _, row in anime_data.iterrows():
        with st.container(border=True):
            col1, col2 = st.columns([1, 2], gap="medium")
            with col1:
                st.image(row['Image'], use_column_width=True)
            with col2:
                st.markdown(f"### #{row['Rank']} - {row['Title']}")
                st.markdown(f"⭐ **Score:** {row['Score']}")
                st.markdown(f"[🔗 View on AniList]({row['Link']})")
else:
    st.info("No anime data available for the current season query.")