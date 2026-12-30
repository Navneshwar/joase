def magic_receipt(amounts):
    total = 0
    for amount in amounts:
        first = amount
        while first >= 10:
            first //= 10
        total += amount * (amount % 10 if amount % 2 else first)
    return total
