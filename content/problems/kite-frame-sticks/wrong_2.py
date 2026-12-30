def kite_frame_sticks(sticks):
    sticks = sorted(sticks, reverse=False)
    for i in range(len(sticks) - 2):
        # For the longest stick, the next two are the best partners.
        if sticks[i] < sticks[i + 1] + sticks[i + 2]:
            return sum(sticks[i:i + 3])
    return 0
