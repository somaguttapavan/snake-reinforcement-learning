"""DQN model definition and checkpoint loading helpers."""

import os

import torch
import torch.nn as nn


class Linear_QNet(nn.Module):
    def __init__(self, input_size=11, hidden_size=256, output_size=3):
        super().__init__()

        self.linear1 = nn.Linear(input_size, hidden_size)
        self.linear2 = nn.Linear(hidden_size, hidden_size)
        self.linear3 = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        x = torch.relu(self.linear1(x))
        x = torch.relu(self.linear2(x))
        x = self.linear3(x)
        return x


def load_trained_model(model_path):
    """Load an existing DQN checkpoint for inference."""
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = Linear_QNet().to(device)

    try:
        state_dict = torch.load(model_path, map_location=device)
    except Exception as error:
        raise RuntimeError(f"Failed to load model checkpoint '{model_path}': {error}") from error

    if not isinstance(state_dict, dict):
        raise ValueError("Checkpoint does not contain a valid state dictionary.")

    try:
        model.load_state_dict(state_dict)
    except RuntimeError as error:
        raise RuntimeError(
            "Model architecture mismatch while loading checkpoint: "
            f"{error}"
        ) from error

    model.eval()
    return model, device
