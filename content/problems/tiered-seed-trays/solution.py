def tiered_seed_trays(water, row, slot):
    amounts = [float(water)]
    for _ in range(row):
        below = [0.0] * (len(amounts) + 1)
        for i, amount in enumerate(amounts):
            share = max(0.0, amount - 1) / 2
            below[i] += share
            below[i + 1] += share
        amounts = below
    return round(min(1.0, amounts[slot]), 9)
