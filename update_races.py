import streamlit as st
import sqlite3
import hashlib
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

    [role="option"]:hover,
    [role="option"][aria-selected="true"],
    ul[role="listbox"] li:hover,
    [data-baseweb="calendar"] [aria-selected="true"],
    [data-baseweb="calendar"] button:hover {
        background-color: #1d4ed8 !important;
        color: #ffffff !important;
    }

    svg {
        fill: #ffffff !important;
        color: #ffffff !important;
    }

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
            full_name TEXT,
            strava_athlete_id TEXT,
            strava_access_token TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            run_date TEXT,
            miles REAL,
            minutes REAL,
            run_type TEXT,
            race_name TEXT,
            source TEXT,
            strava_activity_id TEXT UNIQUE,
            week_id TEXT
        )
    """)
    # Safely migrate columns if upgrading from an earlier schema
    u_cols = [row[1] for row in c.execute("PRAGMA table_info(users)").fetchall()]
    if "full_name" not in u_cols:
        c.execute("ALTER TABLE users ADD COLUMN full_name TEXT")
    if "strava_athlete_id" not in u_cols:
        c.execute("ALTER TABLE users ADD COLUMN strava_athlete_id TEXT")
    if "strava_access_token" not in u_cols:
        c.execute("ALTER TABLE users ADD COLUMN strava_access_token TEXT")

    r_cols = [row[1] for row in c.execute("PRAGMA table_info(runs)").fetchall()]
    if "run_type" not in r_cols:
        c.execute("ALTER TABLE runs ADD COLUMN run_type TEXT DEFAULT 'Training Run'")
    if "source" not in r_cols:
        c.execute("ALTER TABLE runs ADD COLUMN source TEXT DEFAULT 'Manual'")
    if "strava_activity_id" not in r_cols:
        c.execute("ALTER TABLE runs ADD COLUMN strava_activity_id TEXT")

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

def format_seconds(total_sec):
    mins = total_sec // 60
    secs = total_sec % 60
    return f"{mins}:{secs:02d}"

# --- STRAVA OAUTH & ACTIVITY SYNC ---
def exchange_strava_code(auth_code):
    client_id = st.secrets.get("STRAVA_CLIENT_ID", "")
    client_secret = st.secrets.get("STRAVA_CLIENT_SECRET", "")
    if not client_id or not client_secret:
        return None, "STRAVA_CLIENT_ID and STRAVA_CLIENT_SECRET are not configured in Streamlit Secrets."
    resp = requests.post(
        "https://www.strava.com/oauth/token",
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "code": auth_code,
            "grant_type": "authorization_code"
        },
        timeout=10
    )
    if resp.status_code == 200:
        return resp.json(), None
    return None, f"Strava OAuth error ({resp.status_code}): {resp.text}"

def sync_strava_activities(username, access_token):
    """Fetches real Run activities (both daily training runs and races) from Strava API v3."""
    headers = {"Authorization": f"Bearer {access_token}"}
    resp = requests.get(
        "https://www.strava.com/api/v3/athlete/activities",
        headers=headers,
        params={"per_page": 30},
        timeout=10
    )
    if resp.status_code != 200:
        return 0, f"Strava API returned {resp.status_code}. Token may be expired or invalid."

    activities = resp.json()
    imported_count = 0
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    for act in activities:
        if act.get("type") != "Run" and act.get("sport_type") not in ("Run", "TrailRun", "VirtualRun"):
            continue
        act_id = str(act.get("id"))
        dist_meters = act.get("distance", 0)
        moving_sec = act.get("moving_time", 0)
        if dist_meters <= 0 or moving_sec <= 0:
            continue

        miles = round(dist_meters / 1609.344, 2)
        minutes = round(moving_sec / 60.0, 2)
        start_local = act.get("start_date_local", "")[:10]
        try:
            dt = datetime.strptime(start_local, "%Y-%m-%d")
            wk = f"{dt.isocalendar()[0]}-W{dt.isocalendar()[1]:02d}"
        except ValueError:
            wk = get_current_week_id()

        # workout_type == 1 on Strava indicates a Race; otherwise it's a non-race Training Run
        is_race = act.get("workout_type") == 1
        r_type = "Race" if is_race else "Training Run"
        r_name = act.get("name", "Strava Run")

        try:
            c.execute(
                """INSERT INTO runs (username, run_date, miles, minutes, run_type, race_name, source, strava_activity_id, week_id)
                   VALUES (?, ?, ?, ?, ?, ?, 'Strava', ?, ?)""",
                (username, start_local, miles, minutes, r_type, r_name, act_id, wk)
            )
            imported_count += 1
        except sqlite3.IntegrityError:
            # Already synced this Strava activity ID
            pass

    conn.commit()
    conn.close()
    return imported_count, None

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
        clean_text = re.sub(r"<[^>]+>", " ", resp.text)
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

# --- REAL STRAVA & REGISTERED RUNNER LEADERBOARD (UP TO 30 REAL RUNNERS) ---
def get_real_matched_leaderboard(current_username, user_avg_pace):
    week_id = get_current_week_id()
    conn = sqlite3.connect(DB_FILE)
    users_df = pd.read_sql_query("SELECT username, full_name, strava_athlete_id FROM users", conn)
    all_runs_df = pd.read_sql_query("SELECT username, miles, minutes, source, week_id FROM runs", conn)
    conn.close()

    entries = []
    for _, u_row in users_df.iterrows():
        uname = u_row["username"]
        display_name = u_row["full_name"] if u_row["full_name"] else uname
        u_runs = all_runs_df[all_runs_df["username"] == uname]

        total_m = u_runs["miles"].sum() if not u_runs.empty else 0.0
        total_min = u_runs["minutes"].sum() if not u_runs.empty else 0.0
        wk_m = u_runs[u_runs["week_id"] == week_id]["miles"].sum() if not u_runs.empty else 0.0
        pace = (total_min / total_m) if total_m > 0 else None

        has_strava = bool(u_row["strava_athlete_id"]) or (not u_runs.empty and "Strava" in u_runs["source"].values)
        badge = "🟠 Strava Verified" if has_strava else "👟 Logged Runner"

        # Match real runners whose pace is within +/- 1.25 min/mi of the current user (or include all if user hasn't logged yet)
        if uname == current_username or user_avg_pace is None or pace is None or abs(pace - user_avg_pace) <= 1.25:
            entries.append({
                "username": uname,
                "Runner": f"{display_name} (You)" if uname == current_username else display_name,
                "Verification": badge,
                "Weekly Miles": round(wk_m, 2),
                "Avg Pace (min/mi)": round(pace, 2) if pace is not None else None,
                "5K Est. Time": format_seconds(int(pace * 3.10686 * 60)) if pace is not None else "No Runs Yet",
                "is_user": (uname == current_username),
                "pace_diff": abs(pace - user_avg_pace) if (pace is not None and user_avg_pace is not None) else 0.0
            })

    df = pd.DataFrame(entries)
    if df.empty:
        return df

    # Keep current user + top 29 closest real runners (30 max)
    user_part = df[df["is_user"] == True]
    others_part = df[df["is_user"] == False].sort_values(by=["pace_diff", "Weekly Miles"], ascending=[True, False]).head(29)
    combined = pd.concat([user_part, others_part], ignore_index=True)

    combined = combined.sort_values(by=["Weekly Miles", "Avg Pace (min/mi)"], ascending=[False, True], na_position="last").reset_index(drop=True)
    combined.index += 1
    combined.index.name = "Rank"
    return combined

# --- SESSION STATE ---
if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None
if "selected_rival" not in st.session_state:
    st.session_state.selected_rival = None
if "athletic_result" not in st.session_state:
    st.session_state.athletic_result = None

# --- HANDLE STRAVA OAUTH REDIRECT CALLBACK ---
query_params = st.query_params
if "code" in query_params and st.session_state.logged_in_user:
    auth_code = query_params["code"]
    token_data, err = exchange_strava_code(auth_code)
    if token_data:
        access_tok = token_data.get("access_token")
        athlete_info = token_data.get("athlete", {})
        athlete_id = str(athlete_info.get("id", ""))
        conn = sqlite3.connect(DB_FILE)
        conn.execute(
            "UPDATE users SET strava_athlete_id = ?, strava_access_token = ? WHERE username = ?",
            (athlete_id, access_tok, st.session_state.logged_in_user)
        )
        conn.commit()
        conn.close()
        sync_strava_activities(st.session_state.logged_in_user, access_tok)
        st.query_params.clear()
        st.rerun()
    else:
        st.error(err)
        st.query_params.clear()

# --- AUTHENTICATION VIEW ---
if not st.session_state.logged_in_user:
    st.title("🏃 RUNNINGRIVALS.NET")
    st.caption("Sign in to sync your Strava runs, log daily training miles, climb the 10 leagues, and race real Strava runners.")
    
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
            full_n = st.text_input("Your Full Name (for Strava & Athletic.net matching)")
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
user_row = conn.execute("SELECT full_name, strava_athlete_id, strava_access_token FROM users WHERE username = ?", (user,)).fetchone()
conn.close()

saved_full_name = user_row[0] if (user_row and user_row[0]) else user
strava_id = user_row[1] if user_row else None
strava_token = user_row[2] if user_row else None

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
    if strava_id or strava_token:
        st.success("🟠 Strava Connected")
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
    "🏃 Strava Sync & Log Runs",
    "🏆 Weekly Leaderboard (Real Runners)",
    "⚔️ AI Rival Matchup",
    "🏟️ 10 Leagues & Competitions"
])

# === TAB 1: STRAVA SYNC, ATHLETIC.NET & NON-RACE / RACE LOGGING ===
with tab1:
    st.subheader("🟠 Sync Real Runs from Strava")
    st.caption("Connect your Strava account to automatically import all your daily runs, workouts, and races.")

    s_col1, s_col2 = st.columns(2)
    with s_col1:
        strava_client_id = st.secrets.get("STRAVA_CLIENT_ID", "")
        redirect_uri = st.secrets.get("STRAVA_REDIRECT_URI", "https://runningrivels.streamlit.app/")
        if strava_client_id:
            auth_url = (
                f"https://www.strava.com/oauth/authorize?client_id={strava_client_id}"
                f"&response_type=code&redirect_uri={urllib.parse.quote(redirect_uri)}"
                f"&approval_prompt=auto&scope=read,activity:read_all"
            )
            st.link_button("🔗 Connect with Strava OAuth", auth_url)
        else:
            st.info("Add `STRAVA_CLIENT_ID` & `STRAVA_CLIENT_SECRET` in Streamlit Secrets for 1-click Strava OAuth, or paste your Strava Access Token on the right.")

    with s_col2:
        with st.form("strava_token_form"):
            tok_input = st.text_input("Strava Access Token (from strava.com/settings/api)", value=strava_token or "", type="password")
            if st.form_submit_button("🔄 Sync My Strava Runs"):
                if not tok_input.strip():
                    st.warning("Paste your Strava Access Token first.")
                else:
                    conn = sqlite3.connect(DB_FILE)
                    conn.execute("UPDATE users SET strava_access_token = ? WHERE username = ?", (tok_input.strip(), user))
                    conn.commit()
                    conn.close()
                    count, err = sync_strava_activities(user, tok_input.strip())
                    if err:
                        st.error(err)
                    else:
                        st.success(f"Synced {count} new Strava run(s)!")
                        st.rerun()

    st.divider()
    st.subheader("📝 Log Any Run (Training Run, Easy Run, Tempo, Long Run, or Race)")
    with st.form("log_run_form", clear_on_submit=True):
        c1, c2, c3, c4, c5 = st.columns(5)
        r_date = c1.date_input("Date", value=datetime.today())
        r_type = c2.selectbox("Run Type", ["Training Run", "Easy Run", "Long Run", "Tempo / Workout", "Race"])
        r_miles = c3.number_input("Miles Run", min_value=0.1, max_value=100.0, value=3.0, step=0.1)
        r_mins = c4.number_input("Total Time (Minutes)", min_value=0.5, max_value=1000.0, value=22.0, step=0.1)
        r_name = c5.text_input("Run Title / Notes", placeholder="e.g., Morning Neighborhood Loop")
        
        if st.form_submit_button("Save Run"):
            wk = f"{r_date.isocalendar()[0]}-W{r_date.isocalendar()[1]:02d}"
            label = r_name.strip() if r_name.strip() else r_type
            conn = sqlite3.connect(DB_FILE)
            conn.execute(
                """INSERT INTO runs (username, run_date, miles, minutes, run_type, race_name, source, week_id)
                   VALUES (?, ?, ?, ?, ?, ?, 'Manual', ?)""",
                (user, str(r_date), r_miles, r_mins, r_type, label, wk)
            )
            conn.commit()
            conn.close()
            st.success(f"Logged {r_miles} miles ({r_type}) in {r_mins} mins!")
            st.rerun()

    with st.expander("🔍 Optional: Search Athletic.net for an Official Race"):
        with st.form("athletic_search_form"):
            sc1, sc2 = st.columns(2)
            search_name = sc1.text_input("Athlete Full Name", value=saved_full_name)
            chosen_race = sc2.text_input("Race / Meet Name", placeholder="e.g., Mt. SAC Invitational")
            if st.form_submit_button("🔎 Search Athletic.net"):
                if search_name.strip() and chosen_race.strip():
                    with st.spinner(f"Searching Athletic.net for {search_name}..."):
                        st.session_state.athletic_result = search_athletic_net_race(search_name.strip(), chosen_race.strip())
        res = st.session_state.athletic_result
        if res:
            if res["found"]:
                st.success(f"Found: **{res['athlete']}** — **{res['race']}** ({res['event']}) | Time: **{res['raw_time']}**")
                if st.button("➕ Import Race Into My Runs"):
                    today_str = datetime.today().strftime("%Y-%m-%d")
                    wk = get_current_week_id()
                    conn = sqlite3.connect(DB_FILE)
                    conn.execute(
                        """INSERT INTO runs (username, run_date, miles, minutes, run_type, race_name, source, week_id)
                           VALUES (?, ?, ?, ?, 'Race', ?, 'Athletic.net', ?)""",
                        (user, today_str, res["miles"], res["minutes"], f"{res['race']} ({res['event']})", wk)
                    )
                    conn.commit()
                    conn.close()
                    st.session_state.athletic_result = None
                    st.rerun()
            else:
                st.warning(f"No public snippet found. [Open Athletic.net directly]({res['search_link']}) and log it above.")

    st.subheader("Your Prior Runs (Training Runs & Races)")
    if runs_df.empty:
        st.info("No runs logged yet. Sync your Strava account or log a training run above!")
    else:
        display_runs = runs_df[["run_date", "run_type", "race_name", "miles", "minutes", "source"]].copy()
        display_runs["Pace (min/mi)"] = (display_runs["minutes"] / display_runs["miles"]).round(2)
        display_runs.columns = ["Date", "Type", "Title / Event", "Miles", "Minutes", "Source", "Pace (min/mi)"]
        st.dataframe(display_runs, use_container_width=True, hide_index=True)

# === TAB 2: WEEKLY REAL-RUNNER LEADERBOARD ===
with tab2:
    col_a, col_b = st.columns([3, 1])
    with col_a:
        st.subheader(f"Weekly Skill-Matched Leaderboard ({current_week})")
        if avg_pace is not None:
            st.caption(f"Showing real runners matched near your **{avg_pace:.2f} min/mi** pace (up to 30 runners).")
        else:
            st.caption("Sync Strava or log a run to match with real runners at your pace.")
    with col_b:
        st.warning(f"⏳ Resets in: **{time_until_weekly_reset()}**")

    lb_df = get_real_matched_leaderboard(user, avg_pace)
    if not lb_df.empty:
        st.dataframe(
            lb_df[["Runner", "Verification", "Weekly Miles", "Avg Pace (min/mi)", "5K Est. Time"]],
            use_container_width=True
        )
    if len(lb_df) <= 1:
        st.info("You are the first real runner in this pace bracket! Share RunningRivals.net with friends or teammates so their Strava runs appear here.")

# === TAB 3: RIVAL SELECTOR & COMPARISON ===
with tab3:
    st.subheader("Next Run / Race Rival Selector & Head-to-Head")
    lb_df = get_real_matched_leaderboard(user, avg_pace)
    peers_only = lb_df[lb_df["is_user"] == False].reset_index(drop=True) if not lb_df.empty else pd.DataFrame()

    if peers_only.empty:
        st.info("No other real Strava/registered runners are in your bracket yet. Once another runner signs up and logs/syncs runs, you can select them or let AI match you head-to-head!")
    else:
        compare_pace = avg_pace if avg_pace is not None else 7.0
        c_pick, c_ai = st.columns(2)
        with c_pick:
            chosen_name = st.selectbox("Choose a Real Rival Manually:", peers_only["Runner"].tolist())
            if st.button("Set Selected Rival"):
                st.session_state.selected_rival = chosen_name

        with c_ai:
            st.write("Let AI pick your closest real Strava rival based on pace & weekly miles:")
            if st.button("🤖 AI Pick Best Real Rival"):
                valid_peers = peers_only.dropna(subset=["Avg Pace (min/mi)"]).copy()
                if not valid_peers.empty:
                    valid_peers["diff_score"] = (valid_peers["Avg Pace (min/mi)"] - compare_pace).abs() * 10 + (valid_peers["Weekly Miles"] - weekly_miles).abs()
                    best_match = valid_peers.sort_values("diff_score").iloc[0]["Runner"]
                else:
                    best_match = peers_only.iloc[0]["Runner"]
                st.session_state.selected_rival = best_match

        rival_name = st.session_state.selected_rival if st.session_state.selected_rival in peers_only["Runner"].values else peers_only.iloc[0]["Runner"]
        rival_row = peers_only[peers_only["Runner"] == rival_name].iloc[0]

        st.markdown(f"""
        <div class="rival-card">
            <h3>⚔️ Head-to-Head: {saved_full_name} vs. {rival_row['Runner']} ({rival_row['Verification']})</h3>
        </div>
        """, unsafe_allow_html=True)

        m1, m2, m3 = st.columns(3)
        rival_pace = rival_row["Avg Pace (min/mi)"]

        if avg_pace is not None and pd.notna(rival_pace):
            pace_diff = round(avg_pace - rival_pace, 2)
            user_5k_sec = int(avg_pace * 3.10686 * 60)
            rival_5k_sec = int(rival_pace * 3.10686 * 60)
            time_diff_sec = user_5k_sec - rival_5k_sec

            m1.metric(
                "Average Pace (min/mi)",
                f"{avg_pace:.2f} vs {rival_pace:.2f}",
                delta=f"{-pace_diff:+.2f} min/mi faster" if pace_diff < 0 else f"{pace_diff:+.2f} min/mi slower",
                delta_color="normal" if pace_diff <= 0 else "inverse"
            )
            m3.metric(
                "Projected 5K Time",
                f"{format_seconds(user_5k_sec)} vs {rival_row['5K Est. Time']}",
                delta=f"{abs(time_diff_sec)}s {'ahead' if time_diff_sec <= 0 else 'behind'}",
                delta_color="normal" if time_diff_sec <= 0 else "inverse"
            )
        else:
            m1.metric("Average Pace (min/mi)", f"{avg_pace:.2f}" if avg_pace else "--", delta="Sync/log a run to compare")
            m3.metric("Projected 5K Time", format_seconds(int(avg_pace * 3.10686 * 60)) if avg_pace else "--", delta="Sync/log a run to compare")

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
                        <span style="color:#ffffff; font-size:0.9rem;">Tier {lg['tier']} Sanctioned Event • Strava Rival Matching Active</span>
                    </div>
                    """, unsafe_allow_html=True)
