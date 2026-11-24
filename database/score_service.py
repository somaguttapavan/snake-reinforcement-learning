"""Score persistence and retrieval helpers for Snake RL Arena."""

from datetime import datetime, timedelta

import pandas as pd
from sqlalchemy import func
from sqlalchemy.orm import sessionmaker

from database.connection import engine
from database.models import GameSession, EpisodeScore

SessionLocal = sessionmaker(bind=engine)


def _session():
    return SessionLocal()


def save_game_result(session_type, score, model_name=None):
    """Save one completed game as a session with one episode score."""
    db = _session()
    try:
        game_session = GameSession(
            session_type=session_type,
            model_name=model_name,
            episodes_played=1,
            average_score=float(score),
            best_score=int(score),
            worst_score=int(score),
        )
        db.add(game_session)
        db.flush()

        episode = EpisodeScore(
            session_id=game_session.id,
            episode_number=1,
            score=int(score),
        )
        db.add(episode)
        db.commit()
        return game_session.id
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_high_score(session_type=None):
    """Return the highest recorded score, optionally filtered by mode."""
    db = _session()
    try:
        query = db.query(func.max(GameSession.best_score))
        if session_type is not None:
            query = query.filter(GameSession.session_type == session_type)
        result = query.scalar()
        return int(result) if result is not None else 0
    finally:
        db.close()


def get_game_statistics(session_type=None):
    """Return game count and average score, optionally filtered by mode."""
    db = _session()
    try:
        query = db.query(
            func.count(GameSession.id),
            func.avg(GameSession.average_score),
            func.max(GameSession.best_score),
            func.min(GameSession.worst_score),
        )
        if session_type is not None:
            query = query.filter(GameSession.session_type == session_type)
        count, avg, best, worst = query.first()
        return {
            "games_played": int(count or 0),
            "average_score": round(float(avg or 0), 2),
            "best_score": int(best) if best is not None else 0,
            "worst_score": int(worst) if worst is not None else 0,
        }
    finally:
        db.close()


def get_overall_statistics():
    """Return combined statistics for all modes."""
    db = _session()
    try:
        human = get_game_statistics("human")
        ai = get_game_statistics("ai")
        total_count = (human["games_played"] + ai["games_played"])
        if total_count:
            # weighted average across all sessions
            all_avg = db.query(func.avg(GameSession.average_score)).scalar()
            overall_avg = round(float(all_avg or 0), 2)
        else:
            overall_avg = 0.0
        return {
            "total_games": total_count,
            "human_games": human["games_played"],
            "ai_games": ai["games_played"],
            "human_average": human["average_score"],
            "ai_average": ai["average_score"],
            "overall_average": overall_avg,
            "highest_score": get_high_score(None),
            "human_best": human["best_score"],
            "ai_best": ai["best_score"],
        }
    finally:
        db.close()


def get_recent_sessions(limit=10, session_type=None):
    """Return recent sessions as a DataFrame."""
    db = _session()
    try:
        query = db.query(GameSession).order_by(GameSession.created_at.desc())
        if session_type is not None:
            query = query.filter(GameSession.session_type == session_type)
        if limit is not None:
            query = query.limit(limit)
        rows = query.all()
        data = [
            {
                "id": r.id,
                "session_type": r.session_type,
                "model_name": r.model_name,
                "episodes_played": r.episodes_played,
                "average_score": r.average_score,
                "best_score": r.best_score,
                "worst_score": r.worst_score,
                "created_at": r.created_at,
            }
            for r in rows
        ]
        return pd.DataFrame(data)
    finally:
        db.close()


def get_all_sessions(session_type=None, start_date=None, end_date=None, limit=None):
    """Return sessions filtered by mode and optional date range."""
    db = _session()
    try:
        query = db.query(GameSession).order_by(GameSession.created_at.desc())
        if session_type is not None and session_type != "All":
            query = query.filter(GameSession.session_type == session_type)
        if start_date is not None:
            query = query.filter(GameSession.created_at >= start_date)
        if end_date is not None:
            # include the whole end day
            query = query.filter(GameSession.created_at <= end_date + timedelta(days=1))
        if limit is not None:
            query = query.limit(limit)
        rows = query.all()
        data = [
            {
                "id": r.id,
                "session_type": r.session_type,
                "model_name": r.model_name,
                "episodes_played": r.episodes_played,
                "average_score": r.average_score,
                "best_score": r.best_score,
                "worst_score": r.worst_score,
                "created_at": r.created_at,
            }
            for r in rows
        ]
        return pd.DataFrame(data)
    finally:
        db.close()


def get_session(session_id):
    db = _session()
    try:
        return db.query(GameSession).filter(GameSession.id == session_id).first()
    finally:
        db.close()


def get_episode_scores(session_id):
    db = _session()
    try:
        rows = (
            db.query(EpisodeScore)
            .filter(EpisodeScore.session_id == session_id)
            .order_by(EpisodeScore.episode_number)
            .all()
        )
        data = [
            {
                "id": r.id,
                "session_id": r.session_id,
                "episode_number": r.episode_number,
                "score": r.score,
                "created_at": r.created_at,
            }
            for r in rows
        ]
        return pd.DataFrame(data)
    finally:
        db.close()


def get_score_distribution(session_type=None):
    """Return list of final scores for distribution charts."""
    db = _session()
    try:
        query = db.query(GameSession.best_score)
        if session_type is not None and session_type != "All":
            query = query.filter(GameSession.session_type == session_type)
        return [int(r[0]) for r in query.all() if r[0] is not None]
    finally:
        db.close()


def get_scores_over_time(session_type=None, limit=50):
    """Return sessions over time for trend charts."""
    db = _session()
    try:
        query = db.query(GameSession.created_at, GameSession.best_score, GameSession.session_type)
        if session_type is not None and session_type != "All":
            query = query.filter(GameSession.session_type == session_type)
        query = query.order_by(GameSession.created_at.asc()).limit(limit)
        rows = query.all()
        data = [
            {
                "created_at": r[0],
                "score": r[1],
                "session_type": r[2],
            }
            for r in rows
        ]
        df = pd.DataFrame(data)
        if not df.empty:
            df["created_at"] = pd.to_datetime(df["created_at"])
        return df
    finally:
        db.close()


def get_mode_comparison():
    """Return per-mode aggregate metrics for comparison charts."""
    human = get_game_statistics("human")
    ai = get_game_statistics("ai")
    return pd.DataFrame(
        [
            {"mode": "Human", "games_played": human["games_played"], "average_score": human["average_score"], "best_score": human["best_score"]},
            {"mode": "AI", "games_played": ai["games_played"], "average_score": ai["average_score"], "best_score": ai["best_score"]},
        ]
    )


def test_connection():
    try:
        with engine.connect() as connection:
            from sqlalchemy import text
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
