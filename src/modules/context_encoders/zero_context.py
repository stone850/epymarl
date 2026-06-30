from .base import ContextEncoder


class ZeroContextEncoder(ContextEncoder):
    """Baseline encoder that returns no additional context."""

    def encode(self, batch):
        del batch
        return None
