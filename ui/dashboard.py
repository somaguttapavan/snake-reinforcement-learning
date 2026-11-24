"""Shared live-game dashboard UI for Snake RL Arena."""

import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from game.snake_game import SnakeGameAI
from agent.model import load_trained_model
from agent.helper import get_ai_action
from database.score_service import (
    save_game_result,
    get_high_score,
    get_game_statistics,
    get_recent_sessions,
    get_mode_comparison,
)

BASE_DIR = ROOT
MODEL_PATH = BASE_DIR / "models" / "improved_final_snake_dqn.pth"
MODEL_NAME = "improved_final_snake_dqn.pth"


# ---------------- styling ----------------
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

DASHBOARD_CSS = """
<style>
section.main { background-color: #0A0F0A; }
.block-container { padding-top: 0.6rem; }
.snake-card {
    background: linear-gradient(180deg, #121A12 0%, #0D140D 100%);
    border: 1px solid #00FF66;
    border-radius: 12px;
    padding: 10px 12px;
    margin-bottom: 8px;
    box-shadow: 0 0 8px rgba(0,255,102,0.15);
}
.snake-card-row { display:flex; align-items:center; gap:10px; }
.snake-card-icon { font-size: 1.4rem; width: 28px; text-align:center; }
.snake-card-label { color: #B0C4B0; font-size: 0.85rem; }
.snake-card-value { color: #FFFFFF; font-size: 1.15rem; font-weight: 700; }
.new-record-banner {
    background: linear-gradient(90deg, #00FF66 0%, #ADFF2F 100%);
    color: #000000;
    border-radius: 10px;
    padding: 10px 14px;
    font-weight: 800;
    text-align: center;
    margin-top: 8px;
    box-shadow: 0 0 18px rgba(0,255,102,0.5);
}
.ai-ready-pill {
    display:inline-block; background:#00FF66; color:#000;
    border-radius:999px; padding:2px 10px; font-size:0.75rem; font-weight:700;
}
.result-row {
    display:flex; align-items:center; justify-content:space-between;
    padding:6px 8px; border-bottom:1px solid #1F2A1F; font-size:0.85rem;
}
.result-left { display:flex; align-items:center; gap:8px; }
.result-score { color:#00FF66; font-weight:700; }
.result-time { color:#8FA88F; font-size:0.75rem; }
.section-header { color:#00FF66; font-weight:700; font-size:1rem; margin:6px 0; }
.footer { color:#6B7F6B; font-size:0.8rem; text-align:center; margin-top:12px; }
</style>
"""


def inject_css():
    st.markdown(HIDE_CHROME_CSS, unsafe_allow_html=True)
    st.markdown(DASHBOARD_CSS, unsafe_allow_html=True)


# ---------------- model loading ----------------
@st.cache_resource
def load_ai():
    return load_trained_model(str(MODEL_PATH))


# ---------------- session state ----------------
def init_state():
    defaults = {
        "game": None,
        "running": False,
        "active_mode": "human",
        "preferred_mode": "human",
        "direction": "RIGHT",
        "game_saved": False,
        "last_score": 0,
        "new_record": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if st.session_state.get("game") is None:
        st.session_state.running = False


# Arrow keys / WASD are captured with a small inline script that forwards each
# press to the on-screen direction buttons (real Streamlit widgets), so the
# snake steers from the keyboard exactly like clicking the buttons.
KEYBOARD_HTML = """
<div id="snake-keyboard-capture" style="display:none"></div>
<script>
(() => {
  if (window.__snakeKeysInstalled) return;
  window.__snakeKeysInstalled = true;

  const KEY_MAP = {
    ArrowUp: "UP", ArrowDown: "DOWN", ArrowLeft: "LEFT", ArrowRight: "RIGHT",
    w: "UP", s: "DOWN", a: "LEFT", d: "RIGHT",
    W: "UP", S: "DOWN", A: "LEFT", D: "RIGHT",
  };

  const getSignal = () => {
    const el = document.getElementById("snake-direction-signal");
    return el ? el.textContent.trim() : null;
  };

  const clickDirectionButton = (dir) => {
    const btn = Array.from(document.querySelectorAll("button")).find(
      (b) => !b.disabled && b.innerText.replace(/[^A-Za-z]/g, "").includes(dir)
    );
    if (!btn) return false;
    const r = btn.getBoundingClientRect();
    const opts = {
      bubbles: true, cancelable: true, view: window,
      clientX: r.left + r.width / 2, clientY: r.top + r.height / 2,
    };
    btn.dispatchEvent(new PointerEvent("pointerdown", opts));
    btn.dispatchEvent(new MouseEvent("mousedown", opts));
    btn.dispatchEvent(new PointerEvent("pointerup", opts));
    btn.dispatchEvent(new MouseEvent("mouseup", opts));
    btn.dispatchEvent(new MouseEvent("click", opts));
    return true;
  };

  document.addEventListener(
    "keydown",
    (e) => {
      const t = e.target;
      const tag = (t && t.tagName) || "";
      const editable =
        tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" ||
        (t && t.isContentEditable);
      if (editable) return;               // never hijack typing in widgets
      if (e.repeat) return;               // a held key keeps the last direction
      const dir = KEY_MAP[e.key];
      if (!dir) return;
      e.preventDefault();                 // stop the page from scrolling
      // Clicks can be dropped while the game fragment reruns, so click, then
      // verify the app applied the direction (hidden signal element) and
      // retry until it matches or the deadline passes.
      const deadline = Date.now() + 2500;
      let attempts = 0;
      const press = () => {
        attempts++;
        const clicked = clickDirectionButton(dir);
        setTimeout(() => {
          if (getSignal() === dir) return;
          if (Date.now() < deadline) press();
        }, 130);
      };
      press();
    },
    true
  );
})();
</script>
"""


def keyboard_capture():
    """Install the keyboard listener (idempotent, runs once per page)."""
    st.html(KEYBOARD_HTML, unsafe_allow_javascript=True)


def _stat_card(icon, label, value):
    st.markdown(
        f'<div class="snake-card"><div class="snake-card-row">'
        f'<div class="snake-card-icon">{icon}</div>'
        f'<div><div class="snake-card-label">{label}</div>'
        f'<div class="snake-card-value">{value}</div></div></div></div>',
        unsafe_allow_html=True,
    )


def _cached_query(key, producer, ttl=2.0):
    """Throttle database reads inside the fast game loop.

    The fragment reruns every 0.2s; hitting PostgreSQL that often keeps the
    script (and therefore the widgets) busy almost continuously, which makes
    clicks and keyboard steering unreliable. Stats panels only need a refresh
    every couple of seconds, so results are cached in session state.
    """
    now = time.time()
    cache = st.session_state.get("_query_cache") or {}
    entry = cache.get(key)
    if entry is None or now - entry[1] >= ttl:
        try:
            cache[key] = (producer(), now)
        except Exception as error:
            if entry is None:
                raise
            st.error(f"Could not refresh {key}: {error}")
            cache[key] = (entry[0], now)
    st.session_state["_query_cache"] = cache
    return cache[key][0]


def _recent_results():
    st.markdown('<div class="section-header">🕐 Recent Results</div>', unsafe_allow_html=True)
    st.caption("Your latest games:")
    try:
        recent = _cached_query(
            ("recent", 3), lambda: get_recent_sessions(limit=3)
        )
        if recent.empty:
            st.info("No games yet.")
            return
        for _, r in recent.iterrows():
            mode = str(r["session_type"])
            icon = "👤" if mode == "human" else "🤖"
            label = "Human" if mode == "human" else "AI"
            score = r["best_score"]
            ts = r["created_at"]
            try:
                ts_str = pd.to_datetime(ts).strftime("%b %d, %Y · %H:%M")
            except Exception:
                ts_str = str(ts)
            st.markdown(
                f'<div class="result-row"><div class="result-left">'
                f'<span>{icon}</span><span>{label}</span></div>'
                f'<div><span class="result-score">🏆 Score: {score}</span>'
                f'<div class="result-time">{ts_str}</div></div></div>',
                unsafe_allow_html=True,
            )
    except Exception as error:
        st.error(f"Could not load recent results: {error}")


def _quick_analytics():
    try:
        comparison = _cached_query("comparison", get_mode_comparison)
        if not comparison.empty:
            chart_df = comparison.set_index("mode")[["average_score"]]
            st.bar_chart(chart_df, height=180)
            for _, r in comparison.iterrows():
                st.caption(f"{r['mode']}: avg {r['average_score']}")
    except Exception as error:
        st.error(f"Could not load analytics: {error}")


# ---------------- game fragment (module level for stable id) ----------------
@st.fragment(run_every=0.2)
def game_loop(model, device):
    inject_css()
    init_state()

    device_name = "CUDA" if (hasattr(device, "type") and device.type == "cuda") else "CPU"

    preferred = st.session_state.preferred_mode
    running = st.session_state.running
    game = st.session_state.game

    left_col, center_col, right_col = st.columns([1, 2.3, 1.2], gap="medium")

    # ============ LEFT SIDEBAR ============
    with left_col:
        st.markdown('<div class="section-header">🎮 Game Mode</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            if st.button(
                "👤\nHuman Player",
                width="stretch",
                disabled=running,
                type="primary" if preferred == "human" else "secondary",
                key="mode_human",
            ):
                st.session_state.preferred_mode = "human"
        with c2:
            if st.button(
                "🤖\nAI Player",
                width="stretch",
                disabled=running,
                type="primary" if preferred == "ai" else "secondary",
                key="mode_ai",
            ):
                st.session_state.preferred_mode = "ai"

        st.markdown('<div class="section-header">📈 Game Statistics</div>', unsafe_allow_html=True)
        current_mode = st.session_state.active_mode if game is not None else preferred
        try:
            personal_best = _cached_query(
                ("high", current_mode), lambda: get_high_score(current_mode)
            )
            statistics = _cached_query(
                ("stats", current_mode), lambda: get_game_statistics(current_mode)
            )
            current_score = game.score if game is not None else 0
        except Exception:
            personal_best = 0
            statistics = {"games_played": 0, "average_score": 0}
            current_score = 0

        _stat_card("🏆", "Current Score", current_score)
        _stat_card("⭐", "Personal Best", personal_best)
        _stat_card("🎮", "Games Played", statistics["games_played"])
        _stat_card("📊", "Average Score", statistics["average_score"])

        st.markdown('<div class="section-header">🕹️ Controls</div>', unsafe_allow_html=True)
        if st.button("⬆️ UP", width="stretch", disabled=not running, key="ctrl_up"):
            st.session_state.direction = "UP"
        cc1, cc2, cc3 = st.columns(3)
        with cc1:
            if st.button("⬅️ LEFT", width="stretch", disabled=not running, key="ctrl_left"):
                st.session_state.direction = "LEFT"
        with cc2:
            if st.button("⬇️ DOWN", width="stretch", disabled=not running, key="ctrl_down"):
                st.session_state.direction = "DOWN"
        with cc3:
            if st.button("➡️ RIGHT", width="stretch", disabled=not running, key="ctrl_right"):
                st.session_state.direction = "RIGHT"

        if st.button("▶ Start / Restart", width="stretch", disabled=running, key="ctrl_start"):
            st.session_state.game = SnakeGameAI()
            st.session_state.running = True
            st.session_state.active_mode = preferred
            st.session_state.direction = "RIGHT"
            st.session_state.game_saved = False
            st.session_state.last_score = 0
            st.session_state.new_record = False

        if st.button("⏹ Stop Game", width="stretch", disabled=not running, key="ctrl_stop"):
            st.session_state.running = False

    # ============ CENTER ============
    with center_col:
        active_label = "Human Player" if (st.session_state.active_mode == "human") else "AI Player"
        score_now = game.score if game is not None else 0
        hc1, hc2 = st.columns([2, 1])
        with hc1:
            st.markdown(f"### 🎮 {active_label} Game")
        with hc2:
            st.markdown(f"**Live Score: {score_now}**")

        if game is None:
            st.info("Choose a mode and click Start / Restart. (Use arrow keys or buttons)")
        else:
            if st.session_state.running:
                if st.session_state.active_mode == "human":
                    result = game.step_player(st.session_state.direction)
                else:
                    state = game.get_state()
                    action = get_ai_action(state, model, device)
                    result = game.step(action)
                next_state, reward, done, score = result

                if done:
                    st.session_state.running = False
                    st.session_state.last_score = score
                    if not st.session_state.game_saved:
                        try:
                            old_best = get_high_score(st.session_state.active_mode)
                            save_game_result(
                                session_type=st.session_state.active_mode,
                                score=score,
                                model_name=(
                                    MODEL_NAME
                                    if st.session_state.active_mode == "ai"
                                    else None
                                ),
                            )
                            st.session_state.new_record = score > old_best
                            st.session_state.game_saved = True
                        except Exception as error:
                            st.error(f"Could not save game result: {error}")

            # Hidden live signal of the server-side direction; the keyboard
            # capture script reads it to confirm a keypress was applied.
            st.markdown(
                f'<div id="snake-direction-signal" style="display:none">'
                f"{st.session_state.direction}</div>",
                unsafe_allow_html=True,
            )

            frame = game.render()
            st.image(frame, channels="RGB", width=400)
            st.metric("Current Score", game.score)

            if game.game_over:
                st.error("💀 GAME OVER!")
                st.subheader(f"Final Score: {st.session_state.last_score}")
                if st.session_state.new_record:
                    st.markdown(
                        '<div class="new-record-banner">🏆 🎉 Congratulations! NEW PERSONAL HIGH SCORE! 🎉 🏆</div>',
                        unsafe_allow_html=True,
                    )
            elif not st.session_state.running:
                st.warning("Game stopped. Click Start / Restart to play again.")

            if st.session_state.active_mode == "ai" and st.session_state.running:
                st.caption("AI is selecting actions using the trained DQN model.")

        st.divider()
        st.subheader("📊 Scoreboard")
        score_type = (
            st.session_state.active_mode
            if game is not None
            else st.session_state.preferred_mode
        )
        try:
            pb = _cached_query(("high", score_type), lambda: get_high_score(score_type))
            stats = _cached_query(
                ("stats", score_type), lambda: get_game_statistics(score_type)
            )
            sc1, sc2, sc3 = st.columns(3)
            sc1.metric("Personal Best", pb)
            sc2.metric("Games Played", stats["games_played"])
            sc3.metric("Average Score", stats["average_score"])
        except Exception as error:
            st.error(f"Database error: {error}")

    # ============ RIGHT SIDEBAR ============
    with right_col:
        st.markdown('<div class="section-header">🤖 AI Player Mode</div>', unsafe_allow_html=True)
        st.markdown(f"**Model:** {MODEL_NAME}")
        st.markdown(f"**Device:** {device_name}")
        st.markdown('<span class="ai-ready-pill">● Ready</span>', unsafe_allow_html=True)
        st.divider()

        _recent_results()
        st.divider()

        try:
            st.page_link("pages/2_Analytics.py", label="View Details →")
        except Exception:
            st.caption("View Details →")
        st.markdown('<div class="section-header">📊 Quick Analytics</div>', unsafe_allow_html=True)
        _quick_analytics()

    st.markdown(
        '<div class="footer">Snake RL Arena | DQN | PyTorch | Pygame | Streamlit | PostgreSQL &nbsp;|&nbsp; '
        'Built with Reinforcement Learning ❤️</div>',
        unsafe_allow_html=True,
    )


# ---------------- main render ----------------
def render():
    inject_css()
    init_state()
    # Install arrow-key / WASD capture as soon as the page loads
    keyboard_capture()

    try:
        model, device = load_ai()
    except Exception as error:
        st.error(f"AI model loading failed: {error}")
        st.stop()

    game_loop(model, device)