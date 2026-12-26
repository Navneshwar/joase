def coins_for_stars(tokens, energy):
    tokens = sorted(tokens)
    left, right = 0, len(tokens) - 1
    stars = best = 0
    while left <= right:
        if energy >= tokens[left]:
            # Buy stars where they are cheap.
            energy -= tokens[left]
            left += 1
            stars += 1
            best = max(best, stars)
        elif stars > 0:
            # Sell a star where it brings the most.
            energy += tokens[right]
            right -= 1
            stars -= 1
        else:
            break
    return stars
