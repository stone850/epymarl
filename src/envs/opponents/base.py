"""Opponent policy interfaces."""

from abc import ABC, abstractmethod


class OpponentPolicy(ABC):
    """Interface for non-learner-controlled policies."""

    @abstractmethod
    def act(self, observation, available_actions=None):
        """Return one action for one opponent-controlled agent."""
        raise NotImplementedError

    def reset(self, seed=None):
        """Reset policy-local state."""
        return None
