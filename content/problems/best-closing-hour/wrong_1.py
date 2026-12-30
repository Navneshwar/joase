def best_closing_hour(visits):
    # Compare with never opening. A Y saves 1, an N costs 1.
    gain = best = hour = 0
    for i, visit in enumerate(visits, 1):
        gain += 1 if visit == "Y" else -1
        if gain >= best:
            best, hour = gain, i
    return hour
