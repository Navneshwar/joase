def steps_of_one_stairs(blocks):
    height = 0
    for block in sorted(blocks):
        # Go one step up if the block is high enough.
        if block >= height:
            height += 1
    return height
