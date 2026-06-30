"""Random opponent policy for smoke tests and baselines."""

import random

from .base import OpponentPolicy


class RandomPolicy(OpponentPolicy):
    def __init__(self, seed=None):
        self._rng = random.Random(seed)

    def reset(self, seed=None):
        if seed is not None:
            self._rng.seed(seed)

    def act(self, observation, available_actions=None):
        del observation
        if available_actions is None:
            raise ValueError("available_actions is required for RandomPolicy")

        candidates = [
            index for index, available in enumerate(available_actions) if available
        ]
        if not candidates:
            raise ValueError("RandomPolicy received no available actions")
        return self._rng.choice(candidates)
