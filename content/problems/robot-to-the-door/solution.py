def robot_to_the_door(rows, columns):
    ways = [1] * columns
    for _ in range(rows - 1):
        for col in range(1, columns):
            # From above, which is still stored here, plus from the left.
            ways[col] += ways[col - 1]
    return ways[-1]
