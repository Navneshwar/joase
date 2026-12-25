def towers(cubes):
    tops = []
    for cube in cubes:
        # The lowest top that is bigger wastes the least.
        place = bisect_right(tops, cube)
        if place == len(tops):
            tops.append(cube)
        else:
            tops[place] = cube
    return len(tops)
