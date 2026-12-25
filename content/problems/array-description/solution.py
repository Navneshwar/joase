def array_description(numbers, m):
    ways = [0] + [1 if numbers[0] in (0, value) else 0 for value in range(1, m + 1)] + [0]
    for number in numbers[1:]:
        # Neighbours differ by at most one.
        ways = [0] + [(ways[v - 1] + ways[v] + ways[v + 1]) % (10**9 + 7) if number in (0, v) else 0 for v in range(1, m + 1)] + [0]
    return sum(ways) % (10**9 + 7)
