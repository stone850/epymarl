"""Heuristic opponent policy placeholder."""

from .base import OpponentPolicy


class HeuristicPolicy(OpponentPolicy):
    def act(self, observation, available_actions=None):
        raise NotImplementedError(
            "HeuristicPolicy requires an environment-specific implementation."
        )
