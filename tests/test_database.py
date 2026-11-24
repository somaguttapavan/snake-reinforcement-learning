import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.connection import engine
from database.init_db import initialize_database
from database.score_service import (
    save_game_result,
    get_high_score,
    get_game_statistics,
    get_recent_sessions,
)
from sqlalchemy import text


class TestDatabase(unittest.TestCase):
    def test_connection(self):
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1")).scalar()
        self.assertEqual(result, 1)

    def test_table_creation(self):
        initialize_database()
        with engine.connect() as conn:
            tables = conn.execute(
                text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
            ).fetchall()
        names = {t[0] for t in tables}
        self.assertIn("game_sessions", names)
        self.assertIn("episode_scores", names)

    def test_save_human_game(self):
        sid = save_game_result("human", 7)
        self.assertIsInstance(sid, int)
        self.assertGreater(sid, 0)

    def test_save_ai_game(self):
        sid = save_game_result("ai", 12, model_name="improved_final_snake_dqn.pth")
        self.assertIsInstance(sid, int)

    def test_high_score(self):
        save_game_result("human", 100)
        self.assertGreaterEqual(get_high_score("human"), 100)

    def test_statistics(self):
        stats = get_game_statistics("human")
        self.assertIn("games_played", stats)
        self.assertIn("average_score", stats)
        self.assertGreaterEqual(stats["games_played"], 1)

    def test_recent_sessions(self):
        df = get_recent_sessions(limit=5)
        self.assertFalse(df.empty)


if __name__ == "__main__":
    unittest.main()
