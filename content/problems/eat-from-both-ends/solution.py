def eat_from_both_ends(numbers, x):
    # What stays in the middle must have exactly this sum.
    goal = sum(numbers) - x
    if goal < 0:
        return -1
    longest, total, start = -1, 0, 0
    for end, number in enumerate(numbers):
        total += number
        while total > goal:
            total -= numbers[start]
            start += 1
        if total == goal:
            longest = max(longest, end - start + 1)
    return len(numbers) - longest if longest >= 0 else -1
