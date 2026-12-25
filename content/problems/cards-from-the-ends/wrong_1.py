def cards_from_the_ends(points, k):
    n = len(points)
    # The cards that stay are always one block in the middle.
    stay = sum(points[:n - k])
    least = stay
    for i in range(n - k, n - 1):
        stay += points[i] - points[i - (n - k)]
        least = min(least, stay)
    return sum(points) - least
