def four_dice_bags(a, b, c, d):
    count = 0
    last = Counter(d)
    for x in a:
        for y in b:
            for z in c:
                count += last[-(x + y + z)]
    return count
