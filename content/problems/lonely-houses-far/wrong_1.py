def lonely_houses_far(houses, shops, d):
    shops = sorted(shops)
    far = 0
    for house in houses:
        # The first shop that is not too far to the left.
        i = bisect_left(shops, house - d)
        if i == len(shops) or shops[i] >= house + d:
            far += 1
    return far
