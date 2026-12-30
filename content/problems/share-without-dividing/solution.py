def share_without_dividing(total, parts):
    negative = (total < 0) != (parts < 0)
    left, part = abs(total), abs(parts)
    result = 0
    for bit in range(31, -1, -1):
        # Take part away 2 ** bit times at once.
        if part << bit <= left:
            left -= part << bit
            result += 1 << bit
    if negative:
        result = -result
    return min(result, 2147483647)
