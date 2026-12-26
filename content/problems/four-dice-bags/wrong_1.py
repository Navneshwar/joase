def four_dice_bags(a, b, c, d):
    pairs = Counter({x + y for x in a for y in b})
    # Each pair from c and d needs the opposite sum.
    return sum(pairs[-(x + y)] for x in c for y in d)
