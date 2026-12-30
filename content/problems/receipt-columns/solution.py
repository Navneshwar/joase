def receipt_columns(left, right):
    i, j = len(left) - 1, len(right) - 1
    digits = []
    carry = 0
    while i >= 0 or j >= 0 or carry:
        total = carry
        if i >= 0:
            total += int(left[i])
            i -= 1
        if j >= 0:
            total += int(right[j])
            j -= 1
        carry, digit = divmod(total, 10)
        digits.append(str(digit))
    return "".join(reversed(digits))
