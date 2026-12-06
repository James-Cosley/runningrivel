import streamlit as st
import sqlite3
import hashlib
import random
import re
import urllib.parse
import requests
from datetime import datetime, timedelta
import pandas as pd

st.set_page_config(page_title="RunningRivals.net", page_icon="🏃", layout="wide")

# --- ONLY TEXT IS WHITE: EVERYTHING ELSE IS BLACK / DARK BLUE ---
st.markdown("""
<style>
    /* Global Dark Scrollbars */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
        background: #000000 !important;
    }
    ::-webkit-scrollbar-track {
        background: #000000 !important;
    }
    ::-webkit-scrollbar-thumb {
        background: #1d4ed8 !important;
        border-radius: 5px;
    }

    /* Main app, header, toolbar, and containers */
    .stApp, [data-testid="stHeader"], [data-testid="stToolbar"],
    [data-testid="stAppViewContainer"], .main, section {
        background: linear-gradient(135deg, #000000 0%, #050d21 100%) !important;
        background-color: #000000 !important;
        color: #ffffff !important;
        font-size: 1.05rem;
    }

    /* Force ALL text elements to bright white */
    p, label, span, div, li, h1, h2, h3, h4, small, strong, em, a,
    .stMarkdown, [data-testid="stCaptionContainer"], [data-testid="stText"] {
        color: #ffffff !important;
    }

    h1, h2, h3, h4 {
        font-weight: 700 !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div {
        background: linear-gradient(180deg, #000000 0%, #07122b 100%) !important;
        border-right: 1px solid #1d4ed8 !important;
    }

    /* Current Tier box in sidebar */
    .tier-box {
        background: linear-gradient(135deg, #000000 0%, #0a193d 100%) !important;
        border: 1px solid #3b82f6 !important;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.75rem 0 1rem 0;
        color: #ffffff !important;
    }

    /* ALL inputs, number inputs, date inputs, and select boxes */
    input, select, textarea,
    [data-baseweb="input"], [data-baseweb="input"] > div,
    [data-baseweb="base-input"], [data-baseweb="base-input"] > div,
    [data-baseweb="select"], [data-baseweb="select"] > div,
    [data-baseweb="select"] div,
    [data-testid="stSelectbox"] > div,
    [data-testid="stSelectbox"] div,
    [data-testid="stNumberInput"] div,
    [data-testid="stTextInput"] div,
    [data-testid="stDateInput"] div {
        background-color: #060f24 !important;
        color: #ffffff !important;
        border-color: #2563eb !important;
    }

    /* Rival dropdown menu portal, listbox, options, and calendar popup */
    [data-baseweb="popover"], [data-baseweb="popover"] > div,
    [data-baseweb="menu"], [data-baseweb="menu"] > div,
    [data-baseweb="menu"] ul, [data-baseweb="menu"] li,
    [data-baseweb="calendar"], [data-baseweb="calendar"] div,
    [data-baseweb="calendar"] button, [data-baseweb="calendar"] select,
    [role="listbox"], [role="listbox"] div, [role="listbox"] li,
    [role="option"], [role="grid"], [role="gridcell"], [role="columnheader"] {
        background-color: #050c1d !important;
        color: #ffffff !important;
    }

    /* Highlight hovered/selected dropdown option or calendar date in dark blue */
    [role="option"]:hover,
    [role="option"][aria-selected="true"],
    ul[role="listbox"] li:hover,
    [data-baseweb="calendar"] [aria-selected="true"],
    [data-baseweb="calendar"] button:hover {
        background-color: #1d4ed8 !important;
        color: #ffffff !important;
    }

    /* SVG icons (dropdown arrows, calendar icons, eye icon on password) */
    svg {
        fill: #ffffff !important;
        color: #ffffff !important;
    }

    /* Stepper +/- buttons on number inputs */
    [data-testid="stNumberInput"] button {
        background-color: #0a193d !important;
        color: #ffffff !important;
        border-color: #2563eb !important;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        background-color: #050b1a !important;
        border-radius: 6px 6px 0 0;
    }
    button[data-baseweb="tab"] p {
        color: #ffffff !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #0d214f !important;
        border-bottom: 2px solid #60a5fa !important;
    }

    /* Metrics */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #030712 0%, #0a193d 100%) !important;
        border: 1px solid #1d4ed8 !important;
        border-radius: 8px;
        padding: 0.75rem 1rem;
    }
    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 1.75rem !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetricLabel"] p {
        color: #ffffff !important;
        font-size: 0.95rem !important;
    }

    /* All Buttons */
    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #050b1a 0%, #102a63 100%) !important;
        color: #ffffff !important;
        border: 1px solid #3b82f6 !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        background: linear-gradient(135deg, #0a193d 0%, #1d4ed8 100%) !important;
        border-color: #60a5fa !important;
    }

    /* Custom Cards */
    .card, .rival-card {
        background: linear-gradient(135deg, #030712 0%, #0b1d45 100%) !important;
        border: 1px solid #2563eb !important;
        border-radius: 10px;
        padding: 1.2rem;
        margin-bottom: 1rem;
        color: #ffffff !important;
    }

    /* Forms, Expanders, Dataframes, and Alert Boxes */
    [data-testid="stForm"],
    [data-testid="stExpander"],
    [data-testid="stExpander"] > details,
    [data-testid="stExpander"] summary,
    [data-testid="stAlert"],
    [data-testid="stAlert"] > div,
    [data-testid="stDataFrame"],
    [data-testid="stDataFrame"] > div {
        background: linear-gradient(135deg, #030712 0%, #091738 100%) !important;
        background-color: #050c1d !important;
        border: 1px solid #2563eb !important;
        border-radius: 8px !important;
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# --- DATABASE SETUP ---
DB_FILE = "runningrivals.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT,
            full_name TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            run_date TEXT,
            miles REAL,
            minutes REAL,
            race_name TEXT,
            week_id TEXT
        )
    """)
    cols = [row[1] for row in c.execute("PRAGMA table_info(users)").fetchall()]
    if "full_name" not in cols:
        c.execute("ALTER TABLE users ADD COLUMN full_name TEXT")
    conn.commit()
    conn.close()

init_db()

def hash_pw(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_current_week_id():
    now = datetime.utcnow()
    year, week, _ = now.isocalendar()
    return f"{year}-W{week:02d}"

def time_until_weekly_reset():
    now = datetime.utcnow()
    days_ahead = 7 - now.weekday()
    next_monday = (now + timedelta(days=days_ahead)).replace(hour=0, minute=0, second=0, microsecond=0)
    diff = next_monday - now
    days = diff.days
    hours = diff.seconds // 3600
    return f"{days}d {hours}h"

# --- AI ATHLETIC.NET RACE SEARCH ---
EVENT_MILES_MAP = {
    "800m": 0.497, "800": 0.497,
    "1500m": 0.932, "1500": 0.932,
    "1600m": 0.994, "1600": 0.994, "1 mile": 1.0, "mile": 1.0,
    "3000m": 1.864, "3000": 1.864,
    "3200m": 1.988, "3200": 1.988, "2 mile": 2.0,
    "5000m": 3.107, "5000": 3.107, "5k": 3.107,
    "8k": 4.971, "10000m": 6.214, "10k": 6.214,
    "half marathon": 13.109, "marathon": 26.219
}

def parse_time_to_minutes(time_str):
    parts = time_str.strip().split(":")
    try:
        if len(parts) == 2:
            return round(int(parts[0]) + float(parts[1]) / 60.0, 2)
        elif len(parts) == 3:
            return round(int(parts[0]) * 60 + int(parts[1]) + float(parts[2]) / 60.0, 2)
    except ValueError:
        return None
    return None

def search_athletic_net_race(athlete_name, chosen_race):
    query = f'site:athletic.net "{athlete_name}" "{chosen_race}"'
    search_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    athletic_direct_link = f"https://www.athletic.net/Search.aspx?q={urllib.parse.quote(athlete_name)}"

    try:
        resp = requests.get(search_url, headers=headers, timeout=8)
        text = resp.text
        clean_text = re.sub(r"<[^>]+>", " ", text)
        clean_text = re.sub(r"\s+", " ", clean_text)

        time_matches = re.findall(r"\b(\d{1,2}:\d{2}(?::\d{2})?(?:\.\d{1,2})?)\b", clean_text)
        detected_miles = 3.107
        detected_event = "5K"

        lower_combo = (chosen_race + " " + clean_text[:2000]).lower()
        for ev_key, miles_val in EVENT_MILES_MAP.items():
            if ev_key in lower_combo:
                detected_miles = miles_val
                detected_event = ev_key.upper()
                break

        valid_minutes = None
        raw_time = None
        for tm in time_matches:
            mins = parse_time_to_minutes(tm)
            if mins and 1.5 <= mins <= 300.0:
                valid_minutes = mins
                raw_time = tm
                break

        if valid_minutes:
            return {
                "found": True,
                "athlete": athlete_name,
                "race": chosen_race,
                "event": detected_event,
                "miles": detected_miles,
                "minutes": valid_minutes,
                "raw_time": raw_time,
                "search_link": athletic_direct_link
            }
    except Exception:
        pass

    return {
        "found": False,
        "athlete": athlete_name,
        "race": chosen_race,
        "search_link": athletic_direct_link
    }

# --- 10 LEAGUES & COMPETITIONS DATA ---
LEAGUES = [
    {"tier": 1, "name": "League 1: Bronze Stride", "min_miles": 0, "competitions": ["Neighborhood 5K Dash", "Park Loop Time Trial", "Morning Mile Qualifier", "Weekend Fun Run"]},
    {"tier": 2, "name": "League 2: Iron Pacer", "min_miles": 15, "competitions": ["City Bridge 5K", "Riverfront 8K", "Track 3200m Open", "Dawn Patrol Sprint"]},
    {"tier": 3, "name": "League 3: Steel Sprinter", "min_miles": 35, "competitions": ["County 10K Challenge", "Harbor Half-Mile Relay", "Twilight Track Classic", "Hill Climb Invitational"]},
    {"tier": 4, "name": "League 4: Cobalt Endurance", "min_miles": 65, "competitions": ["Metro 10K Championship", "Lakeside 15K", "Mid-Season Mile Showdown", "Endurance Gauntlet"]},
    {"tier": 5, "name": "League 5: Sapphire Tempo", "min_miles": 100, "competitions": ["State Qualifier 5K", "Valley Half-Marathon", "Tempo Track Series", "Coastal 12K"]},
    {"tier": 6, "name": "League 6: Obsidian Vanguard", "min_miles": 150, "competitions": ["Regional 10K Finals", "Summit Trail 15K", "Night Owl 5000m", "Capital City Half"]},
    {"tier": 7, "name": "League 7: Titanium Elite", "min_miles": 220, "competitions": ["National Qualifier 5K", "Grand Canyon 20K", "Premier Track Invitational", "Speedway 10-Miler"]},
    {"tier": 8, "name": "League 8: Diamond Velocity", "min_miles": 300, "competitions": ["Pro-Am 10,000m", "Alpine Ridge Half", "Diamond Mile Finals", "Continental 15K"]},
    {"tier": 9, "name": "League 9: Mythic Marathoner", "min_miles": 400, "competitions": ["World Trial 5000m", "Oceanic Marathon Qualifier", "Legends Track Classic", "Ultra-Pace 25K"]},
    {"tier": 10, "name": "League 10: Apex Olympus", "min_miles": 550, "competitions": ["Apex World Championship 10K", "Olympus Marathon", "Golden Spike Mile", "Titan 50K Finale"]}
]

# --- GENERATE 29 MATCHED PEERS + USER = 30 RUNNERS ---
FIRST_NAMES = ["Alex", "Jordan", "Taylor", "Casey", "Morgan", "Riley", "Cameron", "Avery", "Quinn", "Skyler",
               "Dakota", "Reese", "Hayden", "Parker", "Rowan", "Sawyer", "Emerson", "Finley", "Blake", "Charlie",
               "Drew", "Eden", "Frankie", "Gray", "Harper", "Indigo", "Jules", "Kai", "Logan"]
LAST_NAMES = ["Rivera", "Lee", "Brooks", "Hayes", "Vance", "Cross", "Mercer", "Bennett", "Cole", "Reed",
              "Sloan", "Tate", "Ward", "Price", "Foster", "Griffin", "Keller", "Lawson", "Maddox", "Nash",
              "Owens", "Pierce", "Quinn", "Ross", "Steele", "Thorne", "Vaughn", "Walsh", "Zane"]

def format_seconds(total_sec):
    mins = total_sec // 60
    secs = total_sec % 60
    return f"{mins}:{secs:02d}"

def generate_30_person_leaderboard(username, user_weekly_miles, user_avg_pace):
    week_id = get_current_week_id()
    rng = random.Random(f"{username}_{week_id}")
    ref_pace = user_avg_pace if user_avg_pace is not None else 7.0

    entries = [{
        "Runner": f"{username} (You)",
        "Weekly Miles": round(user_weekly_miles, 2),
        "Avg Pace (min/mi)": round(user_avg_pace, 2) if user_avg_pace is not None else None,
        "5K Est. Time": format_seconds(int(user_avg_pace * 3.10686 * 60)) if user_avg_pace is not None else "Log/Sync Run",
        "is_user": True
    }]

    for i in range(29):
        r_name = f"{FIRST_NAMES[i]} {LAST_NAMES[i].capitalize()}"
        peer_pace = max(4.5, ref_pace + rng.uniform(-0.40, 0.40))
        day_of_week = datetime.utcnow().weekday() + 1
        peer_miles = round(rng.uniform(1.5, 6.5) * day_of_week, 2)
        entries.append({
            "Runner": r_name,
            "Weekly Miles": peer_miles,
            "Avg Pace (min/mi)": round(peer_pace, 2),
            "5K Est. Time": format_seconds(int(peer_pace * 3.10686 * 60)),
            "is_user": False
        })

    df = pd.DataFrame(entries)
    df = df.sort_values(by=["Weekly Miles", "Avg Pace (min/mi)"], ascending=[False, True], na_position="last").reset_index(drop=True)
    df.index += 1
    df.index.name = "Rank"
    return df

# --- SESSION STATE ---
if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None
if "selected_rival" not in st.session_state:
    st.session_state.selected_rival = None
if "athletic_result" not in st.session_state:
    st.session_state.athletic_result = None

# --- AUTHENTICATION VIEW ---
if not st.session_state.logged_in_user:
    st.title("🏃 RUNNINGRIVALS.NET")
    st.caption("Sign in to sync Athletic.net races, log miles, climb the 10 leagues, and battle matched rivals.")
    
    tab_login, tab_signup = st.tabs(["Sign In", "Create Account"])
    
    with tab_login:
        with st.form("login_form"):
            u_in = st.text_input("Username")
            p_in = st.text_input("Password", type="password")
            if st.form_submit_button("Sign In"):
                conn = sqlite3.connect(DB_FILE)
                c = conn.cursor()
                c.execute("SELECT password_hash FROM users WHERE username = ?", (u_in.strip(),))
                row = c.fetchone()
                conn.close()
                if row and row[0] == hash_pw(p_in):
                    st.session_state.logged_in_user = u_in.strip()
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

    with tab_signup:
        with st.form("signup_form"):
            new_u = st.text_input("Choose Username")
            full_n = st.text_input("Your Full Name (for Athletic.net race search)")
            new_p = st.text_input("Choose Password", type="password")
            if st.form_submit_button("Create Account"):
                if not new_u.strip() or not new_p:
                    st.warning("Please enter both a username and password.")
                else:
                    try:
                        conn = sqlite3.connect(DB_FILE)
                        c = conn.cursor()
                        c.execute("INSERT INTO users (username, password_hash, full_name) VALUES (?, ?, ?)",
                                  (new_u.strip(), hash_pw(new_p), full_n.strip() or new_u.strip()))
                        conn.commit()
                        conn.close()
                        st.session_state.logged_in_user = new_u.strip()
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("Username already taken.")
    st.stop()

# --- LOAD LOGGED-IN USER DATA ---
user = st.session_state.logged_in_user
current_week = get_current_week_id()

conn = sqlite3.connect(DB_FILE)
runs_df = pd.read_sql_query("SELECT * FROM runs WHERE username = ? ORDER BY run_date DESC, id DESC", conn, params=(user,))
user_row = conn.execute("SELECT full_name FROM users WHERE username = ?", (user,)).fetchone()
conn.close()

saved_full_name = user_row[0] if (user_row and user_row[0]) else user
total_miles = runs_df["miles"].sum() if not runs_df.empty else 0.0
weekly_miles = runs_df[runs_df["week_id"] == current_week]["miles"].sum() if not runs_df.empty else 0.0

if not runs_df.empty and runs_df["miles"].sum() > 0:
    avg_pace = runs_df["minutes"].sum() / runs_df["miles"].sum()
else:
    avg_pace = None

current_league = LEAGUES[0]
for lg in LEAGUES:
    if total_miles >= lg["min_miles"]:
        current_league = lg

# --- SIDEBAR ---
with st.sidebar:
    st.header(f"Runner: {saved_full_name}")
    st.metric("Total Career Miles", f"{total_miles:.1f} mi")
    st.metric("This Week's Miles", f"{weekly_miles:.1f} mi")
    st.metric("Average Pace", f"{avg_pace:.2f} min/mi" if avg_pace is not None else "No Runs Yet")
    st.markdown(f"""
    <div class="tier-box">
        <strong>Current Tier:</strong><br>
        {current_league['name']}
    </div>
    """, unsafe_allow_html=True)
    if st.button("Sign Out"):
        st.session_state.logged_in_user = None
        st.session_state.selected_rival = None
        st.session_state.athletic_result = None
        st.rerun()

# --- MAIN APP TABS ---
st.title("🏃 RUNNINGRIVALS.NET")
tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Athletic.net AI Sync & Log",
    "🏆 Weekly Leaderboard (Top 30)",
    "⚔️ AI Rival Matchup",
    "🏟️ 10 Leagues & Competitions"
])

# === TAB 1: ATHLETIC.NET AI SEARCH + LOG RUNS ===
with tab1:
    st.subheader("🤖 AI Athletic.net Race Search")
    st.caption("Enter your name and the race you want to pull from Athletic.net.")

    with st.form("athletic_search_form"):
        sc1, sc2 = st.columns(2)
        search_name = sc1.text_input("Athlete Full Name", value=saved_full_name)
        chosen_race = sc2.text_input("Race / Meet Name You Choose", placeholder="e.g., Mt. SAC Invitational or CIF Finals 1600m")
        if st.form_submit_button("🔎 Search Athletic.net for My Race"):
            if not search_name.strip() or not chosen_race.strip():
                st.warning("Enter both your name and the race name.")
            else:
                with st.spinner(f"Searching Athletic.net for {search_name} in {chosen_race}..."):
                    st.session_state.athletic_result = search_athletic_net_race(search_name.strip(), chosen_race.strip())

    res = st.session_state.athletic_result
    if res:
        if res["found"]:
            st.success(f"Found on Athletic.net: **{res['athlete']}** — **{res['race']}** ({res['event']}) | Official Time: **{res['raw_time']}**")
            if st.button("➕ Import This Race Into My Runs"):
                today_str = datetime.today().strftime("%Y-%m-%d")
                wk = get_current_week_id()
                conn = sqlite3.connect(DB_FILE)
                conn.execute(
                    "INSERT INTO runs (username, run_date, miles, minutes, race_name, week_id) VALUES (?, ?, ?, ?, ?, ?)",
                    (user, today_str, res["miles"], res["minutes"], f"{res['race']} ({res['event']})", wk)
                )
                conn.commit()
                conn.close()
                st.session_state.athletic_result = None
                st.rerun()
        else:
            st.warning(f"Could not auto-extract a public result snippet for **{res['athlete']}** in **{res['race']}**. [Open your Athletic.net search directly]({res['search_link']}) and enter the time below:")

    st.divider()
    st.subheader("Log a Run or Race Manually")
    with st.form("log_run_form", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns(4)
        r_date = c1.date_input("Date", value=datetime.today())
        r_miles = c2.number_input("Miles Run", min_value=0.1, max_value=100.0, value=3.1, step=0.1)
        r_mins = c3.number_input("Total Time (Minutes)", min_value=0.5, max_value=1000.0, value=20.0, step=0.1)
        r_race = c4.text_input("Competition / Race Name", value=res["race"] if res else "Training Run")
        
        if st.form_submit_button("Save Run"):
            wk = f"{r_date.isocalendar()[0]}-W{r_date.isocalendar()[1]:02d}"
            conn = sqlite3.connect(DB_FILE)
            conn.execute(
                "INSERT INTO runs (username, run_date, miles, minutes, race_name, week_id) VALUES (?, ?, ?, ?, ?, ?)",
                (user, str(r_date), r_miles, r_mins, r_race, wk)
            )
            conn.commit()
            conn.close()
            st.success(f"Logged {r_miles} miles in {r_mins} mins!")
            st.rerun()

    st.subheader("Your Prior Runs & Races")
    if runs_df.empty:
        st.info("No runs logged yet. Search Athletic.net above or log a run to set your pace!")
    else:
        display_runs = runs_df[["run_date", "race_name", "miles", "minutes"]].copy()
        display_runs["Pace (min/mi)"] = (display_runs["minutes"] / display_runs["miles"]).round(2)
        display_runs.columns = ["Date", "Competition / Event", "Miles", "Minutes", "Pace (min/mi)"]
        st.dataframe(display_runs, use_container_width=True, hide_index=True)

# === TAB 2: WEEKLY 30-PERSON LEADERBOARD ===
with tab2:
    col_a, col_b = st.columns([3, 1])
    with col_a:
        st.subheader(f"Weekly Skill-Matched Leaderboard ({current_week})")
        if avg_pace is not None:
            st.caption(f"Matched with 29 runners near your **{avg_pace:.2f} min/mi** pace.")
        else:
            st.caption("Sync an Athletic.net race or log a run to match with runners at your exact pace.")
    with col_b:
        st.warning(f"⏳ Resets in: **{time_until_weekly_reset()}**")

    lb_df = generate_30_person_leaderboard(saved_full_name, weekly_miles, avg_pace)
    st.dataframe(
        lb_df[["Runner", "Weekly Miles", "Avg Pace (min/mi)", "5K Est. Time"]],
        use_container_width=True
    )

# === TAB 3: RIVAL SELECTOR & COMPARISON ===
with tab3:
    st.subheader("Next Race Rival Selector & Head-to-Head")
    lb_df = generate_30_person_leaderboard(saved_full_name, weekly_miles, avg_pace)
    peers_only = lb_df[lb_df["is_user"] == False].reset_index(drop=True)
    compare_pace = avg_pace if avg_pace is not None else 7.0

    c_pick, c_ai = st.columns(2)
    with c_pick:
        chosen_name = st.selectbox("Choose a Rival Manually:", peers_only["Runner"].tolist())
        if st.button("Set Selected Rival"):
            st.session_state.selected_rival = chosen_name

    with c_ai:
        st.write("Let AI pick your closest statistical rival for your next race:")
        if st.button("🤖 AI Pick Best Rival"):
            peers_only["diff_score"] = (peers_only["Avg Pace (min/mi)"] - compare_pace).abs() * 10 + (peers_only["Weekly Miles"] - weekly_miles).abs()
            best_match = peers_only.sort_values("diff_score").iloc[0]["Runner"]
            st.session_state.selected_rival = best_match

    rival_name = st.session_state.selected_rival or peers_only.iloc[0]["Runner"]
    rival_row = peers_only[peers_only["Runner"] == rival_name].iloc[0]

    st.markdown(f"""
    <div class="rival-card">
        <h3>⚔️ Head-to-Head: {saved_full_name} vs. {rival_row['Runner']}</h3>
    </div>
    """, unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    if avg_pace is not None:
        pace_diff = round(avg_pace - rival_row["Avg Pace (min/mi)"], 2)
        user_5k_sec = int(avg_pace * 3.10686 * 60)
        rival_5k_sec = int(rival_row["Avg Pace (min/mi)"] * 3.10686 * 60)
        time_diff_sec = user_5k_sec - rival_5k_sec

        m1.metric(
            "Average Pace (min/mi)",
            f"{avg_pace:.2f} vs {rival_row['Avg Pace (min/mi)']:.2f}",
            delta=f"{-pace_diff:+.2f} min/mi faster" if pace_diff < 0 else f"{pace_diff:+.2f} min/mi slower",
            delta_color="normal" if pace_diff <= 0 else "inverse"
        )
        m3.metric(
            "Projected 5K Race Time",
            f"{format_seconds(user_5k_sec)} vs {rival_row['5K Est. Time']}",
            delta=f"{abs(time_diff_sec)}s {'ahead' if time_diff_sec <= 0 else 'behind'}",
            delta_color="normal" if time_diff_sec <= 0 else "inverse"
        )
    else:
        m1.metric("Average Pace (min/mi)", f"-- vs {rival_row['Avg Pace (min/mi)']:.2f}", delta="Sync a race first")
        m3.metric("Projected 5K Race Time", f"-- vs {rival_row['5K Est. Time']}", delta="Sync a race first")

    miles_diff = round(weekly_miles - rival_row["Weekly Miles"], 2)
    m2.metric(
        "Weekly Volume (Miles)",
        f"{weekly_miles:.1f} vs {rival_row['Weekly Miles']:.1f}",
        delta=f"{miles_diff:+.1f} mi"
    )

# === TAB 4: 10 LEAGUES & COMPETITIONS ===
with tab4:
    st.subheader("10 Competitive Leagues & Events")
    st.caption(f"You currently have **{total_miles:.1f} career miles** and are competing in **{current_league['name']}**.")

    for lg in LEAGUES:
        unlocked = total_miles >= lg["min_miles"]
        status_badge = "✅ UNLOCKED" if unlocked else f"🔒 Requires {lg['min_miles']} Total Miles"
        with st.expander(f"{lg['name']} — {status_badge}", expanded=(lg["tier"] == current_league["tier"])):
            cols = st.columns(2)
            for idx, comp in enumerate(lg["competitions"]):
                with cols[idx % 2]:
                    st.markdown(f"""
                    <div class="card">
                        <strong>🏅 {comp}</strong><br>
                        <span style="color:#ffffff; font-size:0.9rem;">Tier {lg['tier']} Sanctioned Event • Rival Matching Active</span>
                    </div>
                    """, unsafe_allow_html=True)
