"""Google Research Football adapter placeholder."""

from .multiagentenv import MultiAgentEnv


class GRFWrapper(MultiAgentEnv):
    """Reserved MultiAgentEnv adapter for Google Research Football."""

    def __init__(self, *args, **kwargs):
        raise NotImplementedError(
            "GRFWrapper is a platform placeholder. Confirm dependencies and "
            "implement the adapter before registering env='grf'."
        )
