import streamlit as st
from datetime import datetime

st.set_page_config(page_title="RunningRivals.net", layout="wide")

# Dark Blue & Black Theme CSS
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #05070a 0%, #0b132b 100%);
        color: #f0f4f8;
    }
    .race-card {
        background-color: #111d3a;
        border: 1px solid #1e3a8a;
        border-radius: 10px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }
    h1, h2, h3 {
        color: #3a86ff !important;
    }
    </style>
""", unsafe_allow_html=True)

# Automatically refreshes the data cache every 10 minutes (600 seconds)
@st.cache_data(ttl=600)
def get_race_data():
    # Connect your authorized race data source or AI parser here
    return {
        "last_updated": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "races": [
            {
                "meet_name": "Metro Invitational",
                "date": "2026-12-12",
                "status": "upcoming",
                "location": "Central Stadium",
                "athletes": ["Alex Rivera", "Jordan Lee", "Sam Taylor"]
            },
            {
                "meet_name": "Winter Track Classic",
                "date": "2026-12-19",
                "status": "upcoming",
                "location": "Northside Track",
                "athletes": ["Alex Rivera", "Casey Morgan"]
            },
            {
                "meet_name": "Autumn Qualifier",
                "date": "2026-11-28",
                "status": "completed",
                "location": "Valley High",
                "results": [
                    {"athlete": "Alex Rivera", "event": "1600m", "time": "4:28.14"},
                    {"athlete": "Jordan Lee", "event": "1600m", "time": "4:31.02"}
                ]
            }
        ]
    }

data = get_race_data()

st.title("RUNNINGRIVALS.NET")
st.caption(f"Last synced: {data['last_updated']} (Auto-refreshes every 10 minutes)")

runner_query = st.text_input("Enter your full name to filter races:", placeholder="e.g., Alex Rivera").strip().lower()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Upcoming Races")
    upcoming_found = False
    for race in data["races"]:
        if race["status"] == "upcoming":
            if not runner_query or any(runner_query in a.lower() for a in race["athletes"]):
                upcoming_found = True
                st.markdown(f"""
                <div class="race-card">
                    <h4>{race['meet_name']}</h4>
                    <p><strong>Date:</strong> {race['date']}</p>
                    <p><strong>Location:</strong> {race['location']}</p>
                    <p><strong>Runners:</strong> {', '.join(race['athletes'])}</p>
                </div>
                """, unsafe_allow_html=True)
    if not upcoming_found:
        st.info("No upcoming races found for this runner.")

with col2:
    st.subheader("Completed Races")
    completed_found = False
    for race in data["races"]:
        if race["status"] == "completed":
            matches = [r for r in race["results"] if not runner_query or runner_query in r["athlete"].lower()]
            if matches:
                completed_found = True
                results_html = "".join([f"<p>{r['athlete']} ({r['event']}): <strong>{r['time']}</strong></p>" for r in matches])
                st.markdown(f"""
                <div class="race-card">
                    <h4>{race['meet_name']}</h4>
                    <p><strong>Date:</strong> {race['date']}</p>
                    {results_html}
                </div>
                """, unsafe_allow_html=True)
    if not completed_found:
        st.info("No completed races found for this runner.")
