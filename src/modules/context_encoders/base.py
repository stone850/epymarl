"""Context encoder plugin interface."""

from abc import ABC, abstractmethod


class ContextEncoder(ABC):
    """Produce context features from declared trajectory/history fields."""

    @abstractmethod
    def encode(self, batch):
        """Return context for a learner/controller integration point."""
        raise NotImplementedError
