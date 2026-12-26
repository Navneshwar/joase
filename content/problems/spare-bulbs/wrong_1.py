def spare_bulbs(lights, spare):
    start = broken = best = 0
    for end, light in enumerate(lights):
        broken += light == 0
        # Too many broken lights: give up lights on the left.
        while broken >= spare:
            broken -= lights[start] == 0
            start += 1
        best = max(best, end - start + 1)
    return best
