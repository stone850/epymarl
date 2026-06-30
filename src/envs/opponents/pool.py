"""Opponent policy registry."""


class OpponentPolicyPool:
    def __init__(self):
        self._policies = {}

    def register(self, name, policy):
        if not name:
            raise ValueError("Opponent policy name must be non-empty")
        if name in self._policies:
            raise ValueError(f"Opponent policy already registered: {name}")
        self._policies[name] = policy

    def get(self, name):
        try:
            return self._policies[name]
        except KeyError as exc:
            raise KeyError(f"Unknown opponent policy: {name}") from exc

    def names(self):
        return sorted(self._policies)
