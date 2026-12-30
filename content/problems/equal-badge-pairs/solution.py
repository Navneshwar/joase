def equal_badge_pairs(badges):
    pairs = 0
    seen = Counter()
    for badge in badges:
        # The new one makes a pair with every earlier copy.
        pairs += seen[badge]
        seen[badge] += 1
    return pairs
