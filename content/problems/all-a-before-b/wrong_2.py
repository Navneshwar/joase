def all_a_before_b(belt):
    bananas = removed = 0
    for fruit in belt:
        if fruit == "b":
            bananas += 1
        else:
            # Either this apple goes, or all bananas before it.
            removed = min(removed + 1, bananas - 1)
    return removed
