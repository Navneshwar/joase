def repaint_the_fence(boards, k):
    count = {}
    left = best = 0
    for right, colour in enumerate(boards):
        count[colour] = count.get(colour, 0) + 1
        # Everything except the most common colour must be painted.
        while right - left + 1 - max(count.values()) >= k:
            count[boards[left]] -= 1
            left += 1
        best = max(best, right - left + 1)
    return best
