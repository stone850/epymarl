"""Checkpoint-backed opponent policy placeholder."""

from .base import OpponentPolicy


class CheckpointPolicy(OpponentPolicy):
    def __init__(self, checkpoint_path):
        self.checkpoint_path = checkpoint_path

    def act(self, observation, available_actions=None):
        raise NotImplementedError(
            "CheckpointPolicy loading is reserved for the evaluation milestone."
        )
