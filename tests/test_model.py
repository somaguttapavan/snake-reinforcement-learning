import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import torch

from agent.model import Linear_QNet, load_trained_model
from agent.helper import get_ai_action
import numpy as np


class TestModel(unittest.TestCase):
    def test_architecture(self):
        model = Linear_QNet()
        self.assertEqual(model.linear1.in_features, 11)
        self.assertEqual(model.linear1.out_features, 256)
        self.assertEqual(model.linear2.out_features, 256)
        self.assertEqual(model.linear3.out_features, 3)

    def test_input_output_shape(self):
        model = Linear_QNet()
        model.eval()
        x = torch.zeros(11, dtype=torch.float32)
        with torch.no_grad():
            y = model(x)
        self.assertEqual(tuple(y.shape), (3,))

    def test_load_model(self):
        path = os.path.join("models", "improved_final_snake_dqn.pth")
        model, device = load_trained_model(path)
        self.assertIsNotNone(model)
        self.assertIn(str(device.type) if hasattr(device, "type") else str(device), ["cpu", "cuda"])

    def test_q_value_prediction(self):
        path = os.path.join("models", "improved_final_snake_dqn.pth")
        model, device = load_trained_model(path)
        state = np.zeros(11, dtype=np.float32)
        action = get_ai_action(state, model, device)
        self.assertEqual(len(action), 3)
        self.assertEqual(sum(action), 1)

    def test_missing_model(self):
        with self.assertRaises(FileNotFoundError):
            load_trained_model("models/does_not_exist.pth")


if __name__ == "__main__":
    unittest.main()
