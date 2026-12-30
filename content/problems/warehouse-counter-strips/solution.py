def warehouse_counter_strips(digits, delivery):
    backwards = []
    carry = delivery
    for digit in reversed(digits):
        carry, units = divmod(digit + carry, 10)
        backwards.append(units)
    while carry:
        carry, units = divmod(carry, 10)
        backwards.append(units)
    return backwards[::-1]
