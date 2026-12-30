def remove_short_piece_sum(numbers, p):
    need = sum(numbers) % p
    if need == 0:
        return 0
    # The last place at which each rest of the running sum was seen.
    last = {0: -1}
    shortest = len(numbers)
    rest = 0
    for i, number in enumerate(numbers):
        rest = (rest + number) % p
        before = (rest - need) % p
        if before in last:
            shortest = min(shortest, i - last[before])
        last[rest] = i
    return shortest if shortest < len(numbers) else -1
