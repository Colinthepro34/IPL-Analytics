import streamlit as st
import pandas as pd
import sqlite3
import os
import altair as alt

st.set_page_config(
    page_title="IPL Official Stats Center",
    layout="wide",
    page_icon="🏏",
    initial_sidebar_state="expanded"
)

if 'view' not in st.session_state:
    st.session_state.view = 'Standings'

def set_view(view_name):
    st.session_state.view = view_name

# Force Dark Theme & High Contrast Text
st.markdown("""
    <style>
    /* Import Sports Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Teko:wght@300;500;700&family=Roboto:wght@300;400;700&display=swap');

    /* Force Dark Background for Whole App */
    .stApp {
        background-color: #0f172a; /* Deep Navy */
        color: #f1f5f9; /* White Text */
    }
    
    /* Headers - High Visibility */
    h1, h2, h3 {
        font-family: 'Teko', sans-serif !important;
        color: #ffffff !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Stat Cards - High Contrast */
    .stat-card {
        background-color: #1e293b; /* Lighter Navy */
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        border: 1px solid #334155;
        text-align: center;
        transition: transform 0.2s;
    }
    .stat-card:hover {
        transform: scale(1.02);
        border-color: #F9CD05;
    }
    .stat-value {
        font-size: 42px;
        font-weight: 700;
        font-family: 'Teko', sans-serif;
        color: #ffffff;
    }
    .stat-label {
        font-size: 16px;
        color: #94a3b8; /* Light Grey for subtitles */
        text-transform: uppercase;
        letter-spacing: 1.5px;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #020617; /* Black/Navy */
        border-right: 1px solid #1e293b;
    }
    
    /* Winner Banner - Ensure Text is Readable */
    .winner-banner {
        padding: 2rem;
        border-radius: 15px;
        color: #ffffff;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.5);
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5); /* Drop shadow for text readability */
    }
    
    /* DataFrame/Table Text Fix */
    [data-testid="stDataFrame"] {
        background-color: #1e293b;
        border-radius: 10px;
        padding: 10px;
    }
    
    /* Streamlit Metric Styling Override */
    [data-testid="stMetricValue"] {
        color: #ffffff !important;
    }
    [data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
    }
/* 6. BUTTONS */
    .stButton button {
        width: 100%;
        border-radius: 5px;
        font-weight: bold;
        background-color: #1e293b !important;
        color: #94a3b8 !important;
        border: 1px solid #334155 !important;
    }
    .stButton button:hover {
        border-color: #F9CD05 !important;
        color: #F9CD05 !important;
    }
    .stButton button:focus, .stButton button:active {
        background-color: #F9CD05 !important;
        color: #0f172a !important;
    }
    </style>
""", unsafe_allow_html=True)

# TEAM DATA
TEAMS = {
    "Chennai Super Kings": {"color": "#F9CD05", "logo": "https://upload.wikimedia.org/wikipedia/en/thumb/2/2b/Chennai_Super_Kings_Logo.svg/1200px-Chennai_Super_Kings_Logo.svg.png"},
    "Mumbai Indians": {"color": "#005FA0", "logo": "https://documents.iplt20.com/ipl/MI/Logos/Logooutline/MIoutline.png"},
    "Royal Challengers Bangalore": {"color": "#FF3239", "logo": "https://documents.iplt20.com/ipl/RCB/Logos/Logooutline/RCBoutline.png"},
    "Kolkata Knight Riders": {"color": "#704196", "logo": "https://upload.wikimedia.org/wikipedia/en/thumb/4/4c/Kolkata_Knight_Riders_Logo.svg/1200px-Kolkata_Knight_Riders_Logo.svg.png"},
    "Delhi Capitals": {"color": "#2561AE", "logo": "https://documents.iplt20.com/ipl/DC/Logos/LogoOutline/DCoutline.png"},
    "Delhi Daredevils": {"color": "#2561AE", "logo": "https://documents.iplt20.com/ipl/DC/Logos/LogoOutline/DCoutline.png"},
    "Sunrisers Hyderabad": {"color": "#F7A721", "logo": "https://documents.iplt20.com/ipl/SRH/Logos/Logooutline/SRHoutline.png"},
    "Rajasthan Royals": {"color": "#FF69B4", "logo": "https://documents.iplt20.com/ipl/RR/Logos/RR_Logo.png"},
    "Kings XI Punjab": {"color": "#ED1B24", "logo": "https://documents.iplt20.com/ipl/PBKS/Logos/Logooutline/PBKSoutline.png"},
    "Punjab Kings": {"color": "#ED1B24", "logo": "https://documents.iplt20.com/ipl/PBKS/Logos/Logooutline/PBKSoutline.png"},
    "Gujarat Titans": {"color": "#00FFC0", "logo": "https://documents.iplt20.com/ipl/GT/Logos/Logooutline/GToutline.png"},
    "Lucknow Super Giants": {"color": "#A0CEF8", "logo": "https://upload.wikimedia.org/wikipedia/en/thumb/a/a9/Lucknow_Super_Giants_IPL_Logo.svg/1200px-Lucknow_Super_Giants_IPL_Logo.svg.png"},
    "Deccan Chargers": {"color": "#D9E3EF", "logo": "https://upload.wikimedia.org/wikipedia/en/a/a6/HyderabadDeccanChargers.png"},
    "Rising Pune Supergiant": {"color": "#D11D9B", "logo": "https://upload.wikimedia.org/wikipedia/en/9/9a/Rising_Pune_Supergiant.png"},
    "Rising Pune Supergiants": {"color": "#D11D9B", "logo": "https://upload.wikimedia.org/wikipedia/en/9/9a/Rising_Pune_Supergiant.png"},
    "Pune Warriors": {"color": "#2F9BE3", "logo": "https://upload.wikimedia.org/wikipedia/en/thumb/4/4a/Pune_Warriors_India_IPL_Logo.png/330px-Pune_Warriors_India_IPL_Logo.png"},
    "Gujarat Lions": {"color": "#E04F16", "logo": "https://documents.iplt20.com/ipl/GT/Logos/Logooutline/GToutline.png"},
    "Kochi Tuskers Kerala": {"color": "#9457A5", "logo": "https://upload.wikimedia.org/wikipedia/en/thumb/9/96/Kochi_Tuskers_Kerala_Logo.svg/500px-Kochi_Tuskers_Kerala_Logo.svg.png"}
}
DEFAULT_LOGO = "https://www.iplt20.com/assets/images/ipl-logo-new-old.png"
DEFAULT_COLOR = "#cccccc"

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ipl.db')

if not os.path.exists(db_path):
    st.error(f"Database not found at: {db_path}. Please check the file path.")
    st.stop()

conn = sqlite3.connect(db_path)
df = pd.read_sql("SELECT * FROM ipl_stats", conn)
conn.close()

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://www.iplt20.com/assets/images/ipl-logo-new-old.png", use_container_width=True)
    st.markdown("### ⚙️ Filters")
    
    # 1. Overall Stats Button
    if st.button("🌟 OVERALL STATS", use_container_width=True):
        set_view('Overall')
    
    st.markdown("---")
    
    # 2. Season Selector
    if not df.empty:
        # Default to latest year if not set
        if 'selected_year' not in st.session_state:
            st.session_state.selected_year = sorted(df['season'].unique(), reverse=True)[0]
        st.markdown("### Select Season")
        selected_year = st.selectbox(
            label="",
            options=sorted(df['season'].dropna().unique(), reverse=True),
            index=0,
            key="season_selector"
            )
        season_data = df[df['season'] == selected_year]
    else:
        st.error("No data available.")
        st.stop()

# --- MAIN CONTENT LOGIC ---

# 1. VIEW: OVERALL STATS
if st.session_state.view == 'Overall':
    st.title("🌟 All-Time Records & Highlights")
    
    # --- A. TOP 3 TEAMS (CARD STYLE) ---
    st.markdown("### 🏆 Top 3 Dominant Teams (All Seasons)")
    
    # Calculate Wins per Team across all history
    all_time_wins = df[df['category'] == 'POINTS'].groupby('player_team')['stat1'].sum().sort_values(ascending=False).head(3)
    
    cols = st.columns(3)
    
    for idx, (team_name, total_wins) in enumerate(all_time_wins.items()):
        logo = TEAMS.get(team_name, {}).get("logo", DEFAULT_LOGO)
        color = TEAMS.get(team_name, {}).get("color", DEFAULT_COLOR)
        rank = idx + 1
        
        with cols[idx]:
            st.markdown(f"""
                <div class="stat-card" style="border-top: 5px solid {color};">
                    <div class="stat-label">Rank {rank}</div>
                    <img src="{logo}" style="height: 100px; margin: 15px 0;">
                    <div style="font-size: 24px; font-weight: bold; color: white;">{team_name}</div>
                    <div class="stat-value" style="color: {color};">{int(total_wins)} <span style="font-size:20px;">Wins</span></div>
                </div>
            """, unsafe_allow_html=True)
            
    st.markdown("---")
    
    # --- B. TOP 1 BATSMAN & BOWLER (ALL TIME) ---
    st.markdown("### 🐐 Legends of the League")
    
    c1, c2 = st.columns(2)
    
    # Best Batsman
    with c1:
        best_bat = df[df['category'] == 'BATTING'].groupby('player_team')['stat1'].sum().sort_values(ascending=False).head(1)
        if not best_bat.empty:
            p_name = best_bat.index[0]
            p_runs = best_bat.values[0]
            
            st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">All-Time Leading Run Scorer</div>
                    <div class="stat-value" style="color: #F9CD05; font-size: 50px;">{p_name}</div>
                    <div class="stat-value">{int(p_runs)} <span style="font-size:20px;">Runs</span></div>
                </div>
            """, unsafe_allow_html=True)
            
    # Best Bowler
    with c2:
        best_bowl = df[df['category'] == 'BOWLING'].groupby('player_team')['stat1'].sum().sort_values(ascending=False).head(1)
        if not best_bowl.empty:
            p_name = best_bowl.index[0]
            p_wickets = best_bowl.values[0]
            
            st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">All-Time Leading Wicket Taker</div>
                    <div class="stat-value" style="color: #A0CEF8; font-size: 50px;">{p_name}</div>
                    <div class="stat-value">{int(p_wickets)} <span style="font-size:20px;">Wickets</span></div>
                </div>
            """, unsafe_allow_html=True)

# 2. VIEW: SEASON SPECIFIC (Standings, Batting, Bowling)
else:
    st.title(f"IPL {selected_year} Official Stats")

    # Winner Banner
    points = season_data[season_data['category'] == 'POINTS'].sort_values('stat1', ascending=False)
    if not points.empty:
        winner = points.iloc[0]
        w_team = winner['player_team']
        w_logo = TEAMS.get(w_team, {}).get("logo", DEFAULT_LOGO)
        w_color = TEAMS.get(w_team, {}).get("color", "#F9CD05")
        
        st.markdown(f"""
            <div class="winner-banner" style="background: linear-gradient(90deg, {w_color}44 0%, {w_color}88 100%); border: 1px solid {w_color};">
                <h2 style="margin:0; text-shadow: 2px 2px 4px #000;">🏆 Season Champions: {w_team}</h2>
            </div>
        """, unsafe_allow_html=True)

    col_nav1, col_nav2, col_nav3 = st.columns(3)

    with col_nav1:
        st.button("STANDINGS", use_container_width=True, on_click=set_view, args=('Standings',))
    with col_nav2:
        st.button("ORANGE CAP", use_container_width=True, on_click=set_view, args=('Batting',))
    with col_nav3:
        st.button("PURPLE CAP", use_container_width=True, on_click=set_view, args=('Bowling',))

    st.markdown("---") # Divider

    def make_chart(data, x_col, y_col, color_col, tooltip_cols):
        return alt.Chart(data).mark_bar().encode(
            x=alt.X(x_col, sort='-y', title=None, axis=alt.Axis(labels=True, labelColor='white', labelAngle=-45)),
            y=alt.Y(y_col, title=y_col, axis=alt.Axis(labelColor='white', titleColor='white', gridColor='#334155')),
            color=alt.Color(color_col, scale=None, legend=None),
            tooltip=tooltip_cols
        ).configure(background='#1e293b').configure_axis(
            labelColor='white',
            titleColor='white'
        ).configure_view(
            stroke='transparent'
        ).properties(height=400)

    if st.session_state.view == 'Standings':
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Leaderboard")
            display_data = []
            for i, row in points.iterrows():
                team = row['player_team']
                logo = TEAMS.get(team, {}).get("logo", DEFAULT_LOGO)
                display_data.append({"Rank": i+1, "Logo": logo, "Team": team, "Wins": int(row['stat1'])})
            
            st.dataframe(
                pd.DataFrame(display_data),
                column_config={
                    "Logo": st.column_config.ImageColumn("Logo", width="small"),
                    "Wins": st.column_config.ProgressColumn("Wins", format="%d", min_value=0, max_value=16)
                },
                hide_index=True,
                use_container_width=True
            )

        with col2:
            st.subheader("Win Share")
            source = pd.DataFrame(display_data)
            source['Color'] = source['Team'].apply(lambda x: TEAMS.get(x, {}).get("color", DEFAULT_COLOR))
            
            # Donut Chart with White Text
            c = alt.Chart(source).mark_arc(innerRadius=60).encode(
                theta=alt.Theta(field="Wins", type="quantitative"),
                color=alt.Color(field="Color", type="nominal", scale=None),
                tooltip=["Team", "Wins"]
            ).configure_legend(
                labelColor='white'
            ).configure_view(stroke='transparent')
            
            st.altair_chart(c, use_container_width=True)

    elif st.session_state.view == 'Batting':
        batting = season_data[season_data['category'] == 'BATTING'].copy()
        batting['Runs'] = batting['stat1']
        batting['Balls'] = batting['stat2']
        # Avoid division by zero
        batting['Strike Rate'] = batting.apply(lambda x: (x['Runs'] / x['Balls'] * 100) if x['Balls'] > 0 else 0, axis=1).round(1)
        
        top_batters = batting.sort_values('Runs', ascending=False).head(10)
        
        if not top_batters.empty:
            best = top_batters.iloc[0]
            # Stat Card
            st.markdown(f"""
                <div class="stat-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <div style="text-align:left;">
                            <div class="stat-label">Orange Cap Winner</div>
                            <div class="stat-value" style="color:#F9CD05">{best['player_team']}</div>
                        </div>
                        <div style="text-align:right;">
                            <div class="stat-label">Total Runs</div>
                            <div class="stat-value">{int(best['Runs'])}</div>
                        </div>
                    </div>
                    <hr style="border-color: #334155;">
                    <div style="display:flex; justify-content:space-around;">
                        <div><span class="stat-label">Balls:</span> <span style="color:white; font-weight:bold;">{int(best['Balls'])}</span></div>
                        <div><span class="stat-label">Strike Rate:</span> <span style="color:white; font-weight:bold;">{best['Strike Rate']}</span></div>
                    </div>
                </div>
                <br>
            """, unsafe_allow_html=True)

            st.subheader("Top 10 Run Scorers")
            
            top_batters['Color'] = top_batters['player_team'].apply(lambda x: TEAMS.get(x, {}).get("color", DEFAULT_COLOR))
            
            chart = make_chart(top_batters, 'player_team', 'Runs', 'Color', ['player_team', 'Runs', 'Strike Rate'])
            st.altair_chart(chart, use_container_width=True)

    elif st.session_state.view == 'Bowling':
        bowling = season_data[season_data['category'] == 'BOWLING'].copy()
        bowling['Wickets'] = bowling['stat1']
        bowling['Runs Conceded'] = bowling['stat2']
        
        bowling['Overs'] = (bowling['stat3'] // 6) + (bowling['stat3'] % 6) / 10
        
        bowling['Economy'] = bowling.apply(lambda x: (x['Runs Conceded'] / (x['stat3']/6)) if x['stat3'] > 0 else 0, axis=1).round(2)
        
        top_bowlers = bowling.sort_values('Wickets', ascending=False).head(10)

        if not top_bowlers.empty:
            best = top_bowlers.iloc[0]
            # Stat Card
            st.markdown(f"""
                <div class="stat-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <div style="text-align:left;">
                            <div class="stat-label">Purple Cap Winner</div>
                            <div class="stat-value" style="color:#A0CEF8">{best['player_team']}</div>
                        </div>
                        <div style="text-align:right;">
                            <div class="stat-label">Total Wickets</div>
                            <div class="stat-value">{int(best['Wickets'])}</div>
                        </div>
                    </div>
                    <hr style="border-color: #334155;">
                    <div style="display:flex; justify-content:space-around;">
                        <div><span class="stat-label">Overs:</span> <span style="color:white; font-weight:bold;">{best['Overs']}</span></div>
                        <div><span class="stat-label">Economy:</span> <span style="color:white; font-weight:bold;">{best['Economy']}</span></div>
                    </div>
                </div>
                <br>
            """, unsafe_allow_html=True)

            st.subheader("Top 10 Wicket Takers")
            top_bowlers['Color'] = top_bowlers['player_team'].apply(lambda x: TEAMS.get(x, {}).get("color", DEFAULT_COLOR))
            chart = make_chart(top_bowlers, 'player_team', 'Wickets', 'Color', ['player_team', 'Wickets', 'Economy'])
            st.altair_chart(chart, use_container_width=True)