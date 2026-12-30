def most_seen_birds(seen):
    counts = Counter(seen).values()
    highest = max(counts)
    return sum(count for count in counts if count == highest)
