from src.evaluation.metrics import scalar_summary


def test_scalar_summary_schema():
    summary = scalar_summary("return", [1.0, 2.0, 3.0])

    assert summary == {
        "name": "return",
        "count": 3,
        "mean": 2.0,
        "min": 1.0,
        "max": 3.0,
    }
