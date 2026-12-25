def toll_stairs(toll):
    one = two = 0  # lowest toll to stand one and two steps below
    for i in range(2, len(toll) + 1):
        one, two = min(one + toll[i - 1], two + toll[i - 2]), one
    return one
