"""Snake RL Arena - analytics dashboard."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from database.score_service import (
    get_overall_statistics,
    get_game_statistics,
    get_mode_comparison,
    get_score_distribution,
    get_scores_over_time,
    get_recent_sessions,
)

st.set_page_config(
    page_title="Snake RL Arena - Analytics",
    page_icon="📊",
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

st.title("📊 Analytics Dashboard")
st.caption("Statistics retrieved from PostgreSQL.")

try:
    stats = get_overall_statistics()
except Exception as error:
    st.error(f"Database error: {error}")
    st.stop()

# Top metrics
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

# Mode comparison
st.subheader("Human vs AI Comparison")
try:
    comparison = get_mode_comparison()
    st.dataframe(comparison, width="stretch")
    if not comparison.empty:
        st.bar_chart(comparison.set_index("mode")[["average_score", "best_score"]])
except Exception as error:
    st.error(f"Could not load comparison: {error}")

# Score distribution
st.subheader("Score Distribution")
mode_filter = st.selectbox("Filter by mode", ["All", "human", "ai"], key="dist_mode")
try:
    scores = get_score_distribution(mode_filter)
    if not scores:
        st.info("No scores available yet.")
    else:
        import pandas as pd
        df = pd.DataFrame({"score": scores})
        st.bar_chart(df["score"].value_counts().sort_index())
except Exception as error:
    st.error(f"Could not load score distribution: {error}")

# Trend over time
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

# Recent results
st.subheader("Recent Game Results")
try:
    recent = get_recent_sessions(limit=20)
    if recent.empty:
        st.info("No recent games recorded.")
    else:
        st.dataframe(recent, width="stretch")
except Exception as error:
    st.error(f"Could not load recent results: {error}")
