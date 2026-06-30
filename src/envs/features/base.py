"""Feature extraction interface for environment adapters."""

from abc import ABC, abstractmethod


class FeatureExtractor(ABC):
    """Convert adapter outputs into model-facing features."""

    @abstractmethod
    def transform(self, timestep):
        """Return a feature dictionary for one environment timestep."""
        raise NotImplementedError
