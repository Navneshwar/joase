def plus_or_minus(numbers, target):
    ways = {0: 1}
    for number in numbers:
        following = defaultdict(int)
        for total, count in ways.items():
            following[total + number] += count
            following[total - number] += count
        ways = following
    return ways.get(target, 0)
