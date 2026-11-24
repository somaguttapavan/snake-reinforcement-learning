"""Snake RL Arena - game history page."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
from datetime import date

from database.score_service import get_all_sessions

st.set_page_config(
    page_title="Snake RL Arena - History",
    page_icon="📜",
    layout="wide",
)

st.markdown(
    """<style>
section[data-testid="stSidebar"], section.stSidebar { display: none !important; }
header[data-testid="stHeader"], header { display: none !important; }
#MainMenu { visibility: hidden !important; }
footer { visibility: hidden !important; }
div[data-testid="stToolbar"] { display: none !important; }
div[data-testid="stDecoration"] { display: none !important; }
.stAppToolbar { display: none !important; }
</style>""",
    unsafe_allow_html=True,
)

st.title("📜 Game History")
st.caption("Completed game sessions stored in PostgreSQL.")

# Filters
col1, col2, col3 = st.columns(3)
with col1:
    mode_filter = st.selectbox("Game Mode", ["All", "human", "ai"])
with col2:
    start_date = st.date_input("Start Date", value=None)
with col3:
    end_date = st.date_input("End Date", value=None)

if st.button("🔄 Refresh"):
    st.rerun()

try:
    df = get_all_sessions(
        session_type=mode_filter,
        start_date=start_date if start_date else None,
        end_date=end_date if end_date else None,
    )
except Exception as error:
    st.error(f"Database error: {error}")
    st.stop()

if df.empty:
    st.info("No game history available yet.")
else:
    # Friendly display columns
    display_df = df.rename(
        columns={
            "id": "Session ID",
            "session_type": "Game Mode",
            "model_name": "Model Name",
            "best_score": "Final Score",
            "created_at": "Date/Time",
        }
    )
    st.dataframe(display_df, width="stretch")
    st.caption(f"Total records: {len(df)}")
