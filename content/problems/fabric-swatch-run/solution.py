def fabric_swatch_run(colors, cap):
    counts = collections.Counter()
    left = best = 0
    for right, color in enumerate(colors):
        counts[color] += 1
        # Only the newly added color can exceed the cap.
        while counts[color] > cap:
            counts[colors[left]] -= 1
            left += 1
        best = max(best, right - left + 1)
    return best
