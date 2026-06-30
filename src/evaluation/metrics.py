"""Small metric helpers shared by evaluation and aggregation."""


def scalar_summary(name, values):
    values = list(values)
    if not values:
        raise ValueError("Cannot summarize an empty metric")
    return {
        "name": name,
        "count": len(values),
        "mean": sum(values) / len(values),
        "min": min(values),
        "max": max(values),
    }
