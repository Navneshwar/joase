def magic_receipt(amounts):
    total = 0
    for amount in amounts:
        # The minus sign must not get in the way of the digits.
        digits = str(abs(amount))
        digit = digits[-1] if amount % 2 else digits[0]
        total += amount * int(digit)
    return total
