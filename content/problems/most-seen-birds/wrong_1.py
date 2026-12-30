def most_seen_birds(seen):
    counts = Counter(seen).values()
    highest = max(counts)
    return highest
