def stepping_stones(jumps):
    reach = 0
    for i, jump in enumerate(jumps):
        # A stone beyond your reach: this is the end.
        if i > reach:
            return False
        reach = max(reach, i + jump)
    return True
