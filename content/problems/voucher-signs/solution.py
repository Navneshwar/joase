def voucher_signs(amounts, k):
    ordered = sorted(amounts)
    for i, amount in enumerate(ordered):
        if amount >= 0 or k == 0:
            break
        ordered[i] = -amount
        k -= 1
    total = sum(ordered)
    if k % 2:
        total -= 2 * min(ordered)
    return total
