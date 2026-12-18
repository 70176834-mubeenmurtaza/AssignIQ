def clean(readings):
    """Discard missing values and negative readings. Keep zero."""
    return [x for x in readings if x is not None and x >= 0]


def mean(readings):
    """Return the mean of valid readings or None for an empty list."""
    return sum(readings) / len(readings) if readings else None


values = clean([12, None, -1, 0, 18])
print(values, mean(values))
assert values == [12, 0, 18]
assert mean(values) == 10
# The empty-list check is intentionally missing for teacher review.
