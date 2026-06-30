"""Evaluation orchestration placeholder."""


class Evaluator:
    """Reserved wrapper around EPyMARL evaluation runners."""

    def __init__(self, runner=None):
        self.runner = runner

    def evaluate(self, *args, **kwargs):
        raise NotImplementedError(
            "Evaluator is reserved until the evaluation protocol is implemented."
        )
