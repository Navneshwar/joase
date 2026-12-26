def two_offices(fares):
    return sum(min(f) for f in fares)
