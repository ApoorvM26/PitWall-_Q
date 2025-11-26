"""
F1 Overview Dashboard Page

Displays comprehensive F1 statistics including:
- Season KPIs (leaders, race progress)
- Driver and Constructor standings
- Points progression charts
- Pit stop and speed data
- Fun facts and historical records
- Latest F1 news
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

from core.config import (
    CURRENT_YEAR, DEFAULT_SEASON, TEAM_COLORS, APP_ICON
)
from data_sources.f1_api import (
    get_driver_standings,
    get_constructor_standings,
    get_race_results,
    get_season_schedule,
    get_next_race,
    get_completed_races_count,
    get_driver_results_by_round,
    get_available_seasons,
)
from data_sources.telemetry import (
    get_fastest_pit_stops_season,
    get_top_speeds_session,
    get_latest_session_info,
)
from data_sources.news_web import get_latest_news
from data_sources.fun_facts_web import get_fun_facts, get_historical_records


# Page configuration
st.set_page_config(
    page_title="F1 Dashboard | PitWall IQ",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="auto",  # Better for mobile
)

# Racing header
st.markdown("""
<div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
    <span style="font-size: 2.5rem;">📊</span>
    <div>
        <h1 style="margin: 0; font-family: 'Orbitron', sans-serif; letter-spacing: 2px;">F1 DASHBOARD</h1>
        <p style="margin: 0; color: #E10600; font-size: 0.9rem; letter-spacing: 2px;">RACE SMARTER. KNOW EVERYTHING.</p>
    </div>
</div>
""", unsafe_allow_html=True)

# Racing stripe divider
st.markdown("""
<div style="display: flex; gap: 3px; margin-bottom: 1rem;">
    <div style="width: 30px; height: 3px; background: #E10600;"></div>
    <div style="width: 30px; height: 3px; background: #FFF;"></div>
    <div style="width: 30px; height: 3px; background: #E10600;"></div>
</div>
""", unsafe_allow_html=True)

st.markdown("Live standings, race insights, and comprehensive F1 statistics")

# Season selector
col_season, col_spacer = st.columns([1, 4])
with col_season:
    available_seasons = get_available_seasons()
    selected_season = st.selectbox(
        "Select Season",
        options=available_seasons[:10],  # Show last 10 years
        index=available_seasons.index(CURRENT_YEAR) if CURRENT_YEAR in available_seasons[:10] else 0,
        key="season_selector"
    )

st.divider()

# =============================================================================
# KPI METRICS SECTION
# =============================================================================
st.markdown("### 🏆 Season Overview")

# Fetch data for KPIs
with st.spinner("Loading season data..."):
    driver_standings = get_driver_standings(selected_season)
    constructor_standings = get_constructor_standings(selected_season)
    completed, total = get_completed_races_count(selected_season)
    next_race = get_next_race(selected_season)

# KPI columns
kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

with kpi_col1:
    if driver_standings["success"] and driver_standings["data"]:
        leader = driver_standings["data"][0]
        st.metric(
            label="🏎️ Driver Leader",
            value=leader["full_name"],
            delta=f"{leader['points']:.0f} pts"
        )
    else:
        st.metric(label="🏎️ Driver Leader", value="N/A", delta="No data")

with kpi_col2:
    if constructor_standings["success"] and constructor_standings["data"]:
        leader = constructor_standings["data"][0]
        st.metric(
            label="🏭 Constructor Leader",
            value=leader["name"],
            delta=f"{leader['points']:.0f} pts"
        )
    else:
        st.metric(label="🏭 Constructor Leader", value="N/A", delta="No data")

with kpi_col3:
    st.metric(
        label="🏁 Races Completed",
        value=f"{completed} / {total}",
        delta=f"{(completed/total*100):.0f}% complete" if total > 0 else "Season not started"
    )

with kpi_col4:
    if next_race:
        st.metric(
            label="📅 Next Race",
            value=next_race["race_name"][:20] + "..." if len(next_race["race_name"]) > 20 else next_race["race_name"],
            delta=next_race["date"]
        )
    else:
        st.metric(label="📅 Next Race", value="Season Complete", delta="")

st.divider()

# =============================================================================
# STANDINGS SECTION
# =============================================================================
st.markdown("### 📈 Championship Standings")

standings_tab1, standings_tab2 = st.tabs(["🏎️ Drivers", "🏭 Constructors"])

with standings_tab1:
    if driver_standings["success"] and driver_standings["data"]:
        # Create DataFrame
        df_drivers = pd.DataFrame(driver_standings["data"])
        
        col_table, col_chart = st.columns([1, 1])
        
        with col_table:
            st.markdown("**Driver Standings Table**")
            display_df = df_drivers[["position", "full_name", "team", "points", "wins"]].copy()
            display_df.columns = ["Pos", "Driver", "Team", "Points", "Wins"]
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                height=400
            )
        
        with col_chart:
            st.markdown("**Points Distribution**")
            
            # Bar chart of points
            fig = px.bar(
                df_drivers.head(10),
                x="driver_code",
                y="points",
                color="team",
                color_discrete_map=TEAM_COLORS,
                title=f"Top 10 Drivers - {selected_season}",
                labels={"driver_code": "Driver", "points": "Points", "team": "Team"}
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02)
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning(driver_standings.get("error", "Could not load driver standings"))

with standings_tab2:
    if constructor_standings["success"] and constructor_standings["data"]:
        # Create DataFrame
        df_constructors = pd.DataFrame(constructor_standings["data"])
        
        col_table, col_chart = st.columns([1, 1])
        
        with col_table:
            st.markdown("**Constructor Standings Table**")
            display_df = df_constructors[["position", "name", "points", "wins"]].copy()
            display_df.columns = ["Pos", "Constructor", "Points", "Wins"]
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                height=400
            )
        
        with col_chart:
            st.markdown("**Points Distribution**")
            
            # Bar chart of points
            fig = px.bar(
                df_constructors,
                x="name",
                y="points",
                color="name",
                color_discrete_map=TEAM_COLORS,
                title=f"Constructor Championship - {selected_season}",
                labels={"name": "Constructor", "points": "Points"}
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                showlegend=False,
                xaxis_tickangle=-45
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning(constructor_standings.get("error", "Could not load constructor standings"))

st.divider()

# =============================================================================
# POINTS PROGRESSION CHART
# =============================================================================
st.markdown("### 📉 Points Progression")

with st.spinner("Loading points progression..."):
    progression_data = get_driver_results_by_round(selected_season)

if progression_data["success"] and progression_data["data"]:
    # Let user select drivers to display
    all_drivers = list(progression_data["data"].keys())
    
    # Default to top 5 drivers by final points
    top_drivers = sorted(
        all_drivers,
        key=lambda d: progression_data["data"][d][-1]["cumulative"] if progression_data["data"][d] else 0,
        reverse=True
    )[:5]
    
    selected_drivers = st.multiselect(
        "Select drivers to compare",
        options=all_drivers,
        default=top_drivers,
        max_selections=10
    )
    
    if selected_drivers:
        # Build chart data
        chart_data = []
        for driver in selected_drivers:
            for race in progression_data["data"][driver]:
                chart_data.append({
                    "Driver": driver,
                    "Round": race["round"],
                    "Race": race["race_name"],
                    "Points": race["cumulative"]
                })
        
        df_progression = pd.DataFrame(chart_data)
        
        fig = px.line(
            df_progression,
            x="Round",
            y="Points",
            color="Driver",
            title=f"Championship Points Progression - {selected_season}",
            markers=True,
            hover_data=["Race"]
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Points progression data not available for this season")

st.divider()

# =============================================================================
# PERFORMANCE DATA (PIT STOPS & SPEEDS)
# =============================================================================
st.markdown("### ⚡ Performance Insights")

perf_col1, perf_col2 = st.columns(2)

with perf_col1:
    st.markdown("**🔧 Fastest Pit Stops**")
    
    with st.spinner("Loading pit stop data..."):
        pit_data = get_fastest_pit_stops_season(selected_season, limit=10)
    
    if pit_data["success"] and pit_data["data"]:
        df_pits = pd.DataFrame(pit_data["data"])
        
        # Display table
        display_cols = ["driver_name", "team", "pit_duration", "race_name"]
        display_df = df_pits[display_cols].copy()
        display_df.columns = ["Driver", "Team", "Time (s)", "Race"]
        display_df["Time (s)"] = display_df["Time (s)"].round(3)
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # Bar chart
        fig = px.bar(
            df_pits.head(5),
            x="driver_name",
            y="pit_duration",
            color="team",
            color_discrete_map=TEAM_COLORS,
            title="Top 5 Fastest Pit Stops",
            labels={"driver_name": "Driver", "pit_duration": "Time (seconds)"}
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Pit stop data not available")

with perf_col2:
    st.markdown("**🚀 Top Speeds (Latest Session)**")
    
    with st.spinner("Loading speed data..."):
        speed_data = get_top_speeds_session(limit=10)
        session_info = get_latest_session_info()
    
    if session_info:
        st.caption(f"Session: {session_info.get('meeting_name', 'N/A')} - {session_info.get('session_name', 'N/A')}")
    
    if speed_data["success"] and speed_data["data"]:
        df_speeds = pd.DataFrame(speed_data["data"])
        
        # Display table
        display_cols = ["driver_name", "team", "speed_kph"]
        display_df = df_speeds[display_cols].copy()
        display_df.columns = ["Driver", "Team", "Speed (km/h)"]
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # Bar chart
        fig = px.bar(
            df_speeds.head(5),
            x="driver_name",
            y="speed_kph",
            color="team",
            color_discrete_map=TEAM_COLORS,
            title="Top 5 Speeds",
            labels={"driver_name": "Driver", "speed_kph": "Speed (km/h)"}
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Speed data not available - may require an active or recent session")

st.divider()

# =============================================================================
# FUN FACTS & RECORDS
# =============================================================================
st.markdown("### 🎯 Fun Facts & Historical Records")

facts_col1, facts_col2 = st.columns(2)

with facts_col1:
    st.markdown("**💡 Did You Know?**")
    
    with st.spinner("Loading fun facts..."):
        facts_data = get_fun_facts(limit=5)
    
    if facts_data["success"] and facts_data["data"]:
        for fact in facts_data["data"]:
            with st.container():
                st.markdown(f"""
                <div style="background: linear-gradient(145deg, #1A1A1A, #252525); 
                            padding: 1rem; border-radius: 8px; margin-bottom: 0.5rem;
                            border-left: 3px solid #E10600;">
                    <p style="margin: 0;">{fact['fact']}</p>
                    <small style="color: #888;">Source: {fact['source']}</small>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("Fun facts not available")

with facts_col2:
    st.markdown("**🏆 All-Time Records**")
    
    with st.spinner("Loading records..."):
        records_data = get_historical_records(limit=6)
    
    if records_data["success"] and records_data["data"]:
        for record in records_data["data"]:
            with st.container():
                st.markdown(f"""
                <div style="background: linear-gradient(145deg, #1A1A1A, #252525); 
                            padding: 1rem; border-radius: 8px; margin-bottom: 0.5rem;
                            border-left: 3px solid #FFD700;">
                    <p style="margin: 0; font-weight: bold;">{record['record']}</p>
                    <p style="margin: 0; color: #E10600;">{record['holder']} - {record['value']}</p>
                    <small style="color: #888;">Source: {record['source']}</small>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("Records not available")

st.divider()

# =============================================================================
# NEWS SECTION
# =============================================================================
st.markdown("### 📰 Latest F1 News")

with st.spinner("Loading news..."):
    news_data = get_latest_news(limit=8)

if news_data["success"] and news_data["data"]:
    news_cols = st.columns(2)
    
    for i, article in enumerate(news_data["data"]):
        col_idx = i % 2
        with news_cols[col_idx]:
            with st.container():
                st.markdown(f"""
                <div style="background: #1A1A1A; padding: 1rem; border-radius: 8px; 
                            margin-bottom: 0.5rem; border-left: 3px solid #E10600;">
                    <h4 style="margin: 0 0 0.5rem 0;">
                        <a href="{article['link']}" target="_blank" style="color: #FFF; text-decoration: none;">
                            {article['title'][:80]}{'...' if len(article['title']) > 80 else ''}
                        </a>
                    </h4>
                    <p style="margin: 0; color: #CCC; font-size: 0.9rem;">
                        {article['summary'][:150]}{'...' if len(article['summary']) > 150 else ''}
                    </p>
                    <small style="color: #888;">
                        {article['time_ago']} • {article['source']}
                    </small>
                </div>
                """, unsafe_allow_html=True)
else:
    st.warning("Could not load news. Please try again later.")

# Footer
st.markdown("---")
st.caption(f"Data last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Season: {selected_season}")

