def portion_slip(amount, shares):
    sign = '-' if amount * shares < 0 else ''
    denominator = abs(shares)
    whole, remainder = divmod(abs(amount), denominator)
    prefix = sign + str(whole)
    if remainder == 0:
        return prefix
    digits = []
    positions = {}
    while remainder and remainder not in positions:
        # Equal remainders produce the same future digits.
        positions[remainder] = len(digits)
        digit, remainder = divmod(remainder * 10, denominator)
        digits.append(str(digit))
    if remainder:
        digits.insert(positions[remainder], '(')
        digits.append(')')
    return prefix + '.' + ''.join(digits)
