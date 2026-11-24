"""Snake RL Arena - main dashboard."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
import pandas as pd

from database.connection import engine
from database.score_service import get_overall_statistics, get_recent_sessions, test_connection
from ui.dashboard import render as render_game_dashboard

st.set_page_config(
    page_title="Snake RL Arena",
    page_icon="🐍",
    layout="wide",
)

HIDE_CHROME_CSS = """
<style>
section[data-testid="stSidebar"], section.stSidebar { display: none !important; }
header[data-testid="stHeader"], header { display: none !important; }
#MainMenu { visibility: hidden !important; }
footer { visibility: hidden !important; }
div[data-testid="stToolbar"] { display: none !important; }
div[data-testid="stDecoration"] { display: none !important; }
.stAppToolbar { display: none !important; }
</style>
"""
st.markdown(HIDE_CHROME_CSS, unsafe_allow_html=True)

# Database connection status
db_ok = test_connection()
if not db_ok:
    st.error("PostgreSQL database connection failed. Check your .env configuration.")
    st.stop()

# Top header
header_col, badge_col = st.columns([4, 1])
with header_col:
    st.markdown("## 🐍 Snake RL Arena")
    st.caption("Play Snake yourself or watch your trained DQN agent.")
with badge_col:
    st.markdown(
        '<div style="text-align:right; margin-top:12px;">'
        '<span class="db-badge" style="color:#00FF66; border:1px solid #00FF66; '
        'border-radius:999px; padding:4px 12px; font-size:0.85rem;">'
        '✅ Database Connected</span></div>',
        unsafe_allow_html=True,
    )

tabs = st.tabs(["🎮 Game", "📊 Analytics", "📜 Game History"])

# ---- Game tab ----
with tabs[0]:
    render_game_dashboard()

# ---- Analytics tab ----
with tabs[1]:
    st.title("📊 Analytics Dashboard")
    st.caption("Statistics retrieved from PostgreSQL.")
    try:
        stats = get_overall_statistics()
    except Exception as error:
        st.error(f"Database error: {error}")
        st.stop()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Games", stats["total_games"])
    col2.metric("Human Games", stats["human_games"])
    col3.metric("AI Games", stats["ai_games"])
    col4.metric("Highest Score", stats["highest_score"])

    col5, col6, col7 = st.columns(3)
    col5.metric("Human Average", stats["human_average"])
    col6.metric("AI Average", stats["ai_average"])
    col7.metric("Overall Average", stats["overall_average"])

    st.divider()

    st.subheader("Human vs AI Comparison")
    try:
        from database.score_service import get_mode_comparison, get_score_distribution, get_scores_over_time
        comparison = get_mode_comparison()
        st.dataframe(comparison, width="stretch")
        if not comparison.empty:
            st.bar_chart(comparison.set_index("mode")[["average_score", "best_score"]])
    except Exception as error:
        st.error(f"Could not load comparison: {error}")

    st.subheader("Score Distribution")
    mode_filter = st.selectbox("Filter by mode", ["All", "human", "ai"], key="dist_mode")
    try:
        scores = get_score_distribution(mode_filter)
        if not scores:
            st.info("No scores available yet.")
        else:
            df = pd.DataFrame({"score": scores})
            st.bar_chart(df["score"].value_counts().sort_index())
    except Exception as error:
        st.error(f"Could not load score distribution: {error}")

    st.subheader("Score History Over Time")
    trend_filter = st.selectbox("Filter trend by mode", ["All", "human", "ai"], key="trend_mode")
    try:
        trend_df = get_scores_over_time(trend_filter)
        if trend_df.empty:
            st.info("No trend data available yet.")
        else:
            st.line_chart(trend_df.set_index("created_at")[["score"]])
    except Exception as error:
        st.error(f"Could not load trend data: {error}")

    st.subheader("Recent Game Results")
    try:
        recent = get_recent_sessions(limit=20)
        if recent.empty:
            st.info("No recent games recorded.")
        else:
            st.dataframe(recent, width="stretch")
    except Exception as error:
        st.error(f"Could not load recent results: {error}")

# ---- Game History tab ----
with tabs[2]:
    st.title("📜 Game History")
    st.caption("Completed game sessions stored in PostgreSQL.")
    from database.score_service import get_all_sessions
    from datetime import date

    col1, col2, col3 = st.columns(3)
    with col1:
        mode_filter = st.selectbox("Game Mode", ["All", "human", "ai"], key="hist_mode")
    with col2:
        start_date = st.date_input("Start Date", value=None, key="hist_start")
    with col3:
        end_date = st.date_input("End Date", value=None, key="hist_end")

    if st.button("🔄 Refresh", key="hist_refresh"):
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

pass