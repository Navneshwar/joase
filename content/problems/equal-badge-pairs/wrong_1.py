def equal_badge_pairs(badges):
    pairs = 0
    seen = Counter()
    for badge in badges:
        # The new one makes a pair with every earlier copy.
        seen[badge] += 1
        pairs += seen[badge]
    return pairs
