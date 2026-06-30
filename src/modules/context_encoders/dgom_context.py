from .base import ContextEncoder


class DGOMContextEncoder(ContextEncoder):
    """Reserved GL-DGOM context encoder interface."""

    def encode(self, batch):
        raise NotImplementedError(
            "DGOMContextEncoder is an interface placeholder; GL-DGOM training "
            "logic is intentionally not implemented yet."
        )
