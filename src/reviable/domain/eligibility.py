def check_value(actual, operator, wanted):
    """Compare one fact about an offer with one customer requirement."""
    if actual is None:
        return "unknown"

    if operator == "eq":
        matches = actual == wanted
    elif operator == "gte":
        matches = actual >= wanted
    elif operator == "lte":
        matches = actual <= wanted
    else:
        raise ValueError(f"Unknown operator: {operator}")

    return "pass" if matches else "fail"
