def trio_trays(sizes, gap):
    ordered = sorted(sizes)
    trays = []
    for i in range(0, len(ordered), 3):
        if ordered[i + 2] - ordered[i] >= gap:
            return []
        trays.append(ordered[i:i + 3])
    return trays
