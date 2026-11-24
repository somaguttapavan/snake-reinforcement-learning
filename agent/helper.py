"""Inference helpers for the trained DQN agent."""

import numpy as np
import torch


def get_ai_action(state, model, device):
    """Predict Q-values and return a one-hot action list."""
    state_array = np.array(state, dtype=np.float32).reshape(-1)

    if state_array.shape[0] != 11:
        raise ValueError(
            f"Expected an 11-feature state, received {state_array.shape[0]} features."
        )

    state_tensor = torch.tensor(state_array, dtype=torch.float32, device=device)

    with torch.no_grad():
        q_values = model(state_tensor)

    move = int(torch.argmax(q_values).item())

    if move < 0 or move > 2:
        raise ValueError(f"Invalid action index predicted: {move}")

    action = [0, 0, 0]
    action[move] = 1
    return action
