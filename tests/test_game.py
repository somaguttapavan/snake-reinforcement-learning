import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import numpy as np

from game.snake_game import SnakeGameAI, BLOCK_SIZE, GRID_WIDTH, GRID_HEIGHT


class TestSnakeGame(unittest.TestCase):
    def setUp(self):
        self.game = SnakeGameAI()
        self.game.reset()

    def test_initialization(self):
        self.assertEqual(self.game.score, 0)
        self.assertFalse(self.game.game_over)
        self.assertEqual(len(self.game.snake), 3)

    def test_initial_snake_length(self):
        self.assertEqual(len(self.game.snake), 3)

    def test_food_placement(self):
        self.assertIsNotNone(self.game.food)
        self.assertNotIn(self.game.food, self.game.snake)

    def test_state_shape(self):
        state = self.game.get_state()
        self.assertEqual(state.shape, (11,))
        self.assertEqual(state.dtype, np.int64)

    def test_step_returns_structure(self):
        result = self.game.step([1, 0, 0])
        self.assertEqual(len(result), 4)
        next_state, reward, done, score = result
        self.assertEqual(next_state.shape, (11,))
        self.assertIsInstance(bool(done), bool)

    def test_step_int_action(self):
        result = self.game.step(0)
        self.assertEqual(len(result), 4)

    def test_movement(self):
        old_head = self.game.head
        self.game.step([1, 0, 0])
        self.assertNotEqual(self.game.head, old_head)

    def test_wall_collision(self):
        # move right repeatedly until wall
        done = False
        for _ in range(50):
            _, _, done, _ = self.game.step([1, 0, 0])
            if done:
                break
        self.assertTrue(done)
        self.assertTrue(self.game.game_over)

    def test_direction_reversal_prevention(self):
        self.game.direction = "RIGHT"
        self.game.step_player("LEFT")
        self.assertEqual(self.game.direction, "RIGHT")

    def test_step_player_game_over(self):
        self.game.game_over = True
        state, reward, done, score = self.game.step_player("UP")
        self.assertTrue(done)

    def test_render_shape(self):
        frame = self.game.render()
        self.assertEqual(frame.shape, (400, 400, 3))


if __name__ == "__main__":
    unittest.main()
