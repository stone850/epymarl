"""Result aggregation helpers."""


def mean_metric(summaries, metric_name):
    matched = [item["mean"] for item in summaries if item.get("name") == metric_name]
    if not matched:
        raise ValueError(f"No summaries found for metric: {metric_name}")
    return sum(matched) / len(matched)
