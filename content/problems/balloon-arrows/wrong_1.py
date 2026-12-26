def balloon_arrows(balloons):
    arrows = 0
    last_arrow = -inf
    for left, right in sorted(balloons, key=lambda balloon: balloon[1]):
        if left >= last_arrow:
            # Shoot at the far right end to hit as many later ones as possible.
            arrows += 1
            last_arrow = right
    return arrows
