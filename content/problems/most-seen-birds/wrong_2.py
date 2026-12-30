def most_seen_birds(seen):
    counts = Counter(seen).values()
    highest = max(counts)
    return sum(1 for count in counts if count == highest)
