def fewest_jumps(jumps):
    count = end = reach = 0
    for i in range(len(jumps) - 1):
        reach = max(reach, i + jumps[i])
        # Everything the last jump could reach is used up.
        if i == end:
            count += 1
            end = reach
    return count
