def three_sticks(sticks):
    sticks = sorted(sticks)
    count = 0
    for longest in range(len(sticks) - 1, 1, -1):
        left, right = 0, longest - 1
        while left < right:
            if sticks[left] + sticks[right] >= sticks[longest]:
                # Every stick from left to right - 1 works with right too.
                count += right - left
                right -= 1
            else:
                left += 1
    return count
