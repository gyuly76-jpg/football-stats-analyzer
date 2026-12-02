import os
from datetime import date, datetime
import os
from datetime import date
import requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Football Stats Analyzer", page_icon="⚽", layout="wide")

API_BASE = "https://v3.football.api-sports.io"

LEAGUES = {
    "Premier League": 39,
    "La Liga": 140,
    "Serie A": 135,
    "Bundesliga": 78,
    "Ligue 1": 61,
    "Champions League": 2,
    "Europa League": 3,
}

def get_key():
    try:
        return st.secrets["API_FOOTBALL_KEY"]
    except Exception:
        return os.getenv("API_FOOTBALL_KEY", "")

def api_get(endpoint, params):
    key = get_key()
    if not key:
        st.error("Chiave API mancante. Configurala nei Secrets di Streamlit.")
        return None
    try:
        response = requests.get(
            API_BASE + endpoint,
            headers={"x-apisports-key": key},
            params=params,
            timeout=25
        )
        response.raise_for_status()
        data = response.json()
        if data.get("errors"):
            st.error(f"Errore API: {data['errors']}")
            return None
        return data.get("response", [])
    except requests.RequestException as e:
        st.error(f"Errore di collegamento: {e}")
        return None

def season_for_day(day):
    return day.year if day.month >= 7 else day.year - 1

def get_stats(fixture_id):
    data = api_get("/fixtures/statistics", {"fixture": fixture_id})
    if not data:
        return []
    return data

def stat_value(stats, name):
    for item in stats:
        for stat in item.get("statistics", []):
            if stat.get("type") == name:
                return stat.get("value")
    return None

st.title("⚽ Football Stats Analyzer")
st.caption("Analisi statistica delle partite - API-Football")

with st.sidebar:
    st.header("Impostazioni")
    league_name = st.selectbox("Campionato", list(LEAGUES.keys()))
    selected_day = st.date_input("Data partite", date.today())
    show_stats = st.checkbox("Carica statistiche dettagliate", True)

league_id = LEAGUES[league_name]
season = season_for_day(selected_day)

st.subheader(f"{league_name} - {selected_day.strftime('%d/%m/%Y')}")

if st.button("🔍 ANALIZZA PARTITE", type="primary"):
    fixtures = api_get("/fixtures", {
        "league": league_id,
        "season": season,
        "date": selected_day.isoformat()
    })

    if fixtures is None:
        st.stop()

    if not fixtures:
        st.warning("Nessuna partita trovata per questa data e questo campionato.")
        st.stop()

    st.success(f"Trovate {len(fixtures)} partite")

    for match in fixtures:
        fixture = match["fixture"]
        teams = match["teams"]
        goals = match["goals"]
        home = teams["home"]["name"]
        away = teams["away"]["name"]
        status = fixture["status"]["short"]
        fixture_id = fixture["id"]

        with st.expander(f"⚽ {home} - {away} | {fixture['date'][11:16]}"):
            st.write(f"**Stato:** {fixture['status']['long']}")

            if goals["home"] is not None:
                st.subheader(f"{goals['home']} - {goals['away']}")
                total_goals = goals["home"] + goals["away"]

                c1, c2, c3 = st.columns(3)
                c1.metric("Gol totali", total_goals)
                c2.metric("Over 1.5", "Sì" if total_goals >= 2 else "No")
                c3.metric("Over 2.5", "Sì" if total_goals >= 3 else "No")

                both = goals["home"] > 0 and goals["away"] > 0
                st.metric("Gol entrambe le squadre", "Sì" if both else "No")
            else:
                st.info("Partita non ancora terminata: risultato non disponibile.")

            if show_stats and status in ["FT", "AET", "PEN"]:
                with st.spinner("Caricamento statistiche..."):
                    stats = get_stats(fixture_id)

                if stats and len(stats) >= 2:
                    rows = []
                    categories = [
                        "Total Shots",
                        "Shots on Goal",
                        "Corner Kicks",
                        "Fouls",
                        "Yellow Cards",
                        "Red Cards",
                        "Ball Possession"
                    ]

                    for category in categories:
                        home_value = stat_value([stats[0]], category)
                        away_value = stat_value([stats[1]], category)
                        rows.append({
                            "Statistica": category,
                            home: home_value if home_value is not None else "-",
                            away: away_value if away_value is not None else "-"
                        })

                    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
                else:
                    st.info("Statistiche dettagliate non disponibili per questa partita.")

            st.caption(f"ID partita: {fixture_id}")

else:
    st.info("Scegli il campionato e la data, poi premi ANALIZZA PARTITE.")

st.divider()
st.caption("Football Stats Analyzer | Dati forniti da API-Football")

from collections import defaultdict

import pandas as pd 
import requests
import streamlit as st

# Football Stats Analyzer - MVP
# Provider: API-Football (API-Sports), REST API v3
# Keep your API key secret: set API_FOOTBALL_KEY as an environment variable.


API_BASE = "https://v3.football.api-sports.io"
API_KEY = os.getenv("API_FOOTBALL_KEY", "")

          
TOP_LEAGUES = {
    39: "Premier League",
    140: "La Liga",
    135: "Serie A",
    78: "Bundesliga",
    61: "Ligue 1",
    2: "UEFA Champions League",
    3: "UEFA Europa League",
}
