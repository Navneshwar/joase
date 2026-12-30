def equal_blocks_of_lights(lights):
    total = before = 0
    run = 1
    for a, b in zip(lights, lights[1:]):
        if a == b:
            run += 1
        else:
            # Between two blocks there are as many pieces as the smaller one is long.
            total += min(before, run)
            before, run = run, 1
    return total + min(before, run)
