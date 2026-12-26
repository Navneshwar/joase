def longest_good_fence(fence):
    best = 0
    # The bottom entry is the last place that can not be part of a good piece.
    places = [-1]
    for i, post in enumerate(fence):
        if post == "(":
            places.append(i)
        else:
            places.pop()
            if places:
                best = max(best, i - places[-1])
            else:
                places.append(i)
    return best
