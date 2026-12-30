def saw_the_long_board(n, marks):
    places = [0, *sorted(marks), n]
    @cache
    def cost(left, right):
        # No mark between the two ends: nothing to saw.
        if right - left < 2:
            return 0
        cheapest = min(cost(left, i) + cost(i, right) for i in range(left + 1, right))
        return places[right] - places[left] + cheapest
    return cost(0, len(places) - 1)
