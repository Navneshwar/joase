def fair_shop_shares(amounts, shops):
    low, high = 1, max(amounts)
    while low < high:
        share = (low + high) // 2
        # Round up: a rest needs a shop of its own.
        needed = sum((amount + share - 1) // share for amount in amounts)
        if needed <= shops:
            high = share
        else:
            low = share + 1
    return low
