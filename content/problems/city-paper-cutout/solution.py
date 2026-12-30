def city_paper_cutout(houses):
    outline = []
    # The heap shows the tallest house first, with its right end.
    active = []
    i = 0
    for x in sorted({edge for left, right, _ in houses for edge in (left, right)}):
        while i < len(houses) and houses[i][0] <= x:
            heappush(active, (-houses[i][2], houses[i][1]))
            i += 1
        # Houses that ended may stay in the heap until they are on top.
        while active and active[0][1] <= x:
            heappop(active)
        height = -active[0][0] if active else 0
        if not outline or outline[-1][1] != height:
            outline.append([x, height])
    return outline
