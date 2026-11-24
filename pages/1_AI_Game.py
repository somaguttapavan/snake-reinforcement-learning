"""Snake RL Arena - playable game page (Human and AI modes)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from ui.dashboard import render as render_game_dashboard

st.set_page_config(
    page_title="Snake RL Arena - Game",
    page_icon="🐍",
    layout="wide",
)

render_game_dashboard()