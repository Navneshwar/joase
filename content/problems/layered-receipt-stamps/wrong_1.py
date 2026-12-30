def layered_receipt_stamps(total):
    # A stamp supplies at most one unit in each column.
    return max(total.count(digit) for digit in set(total))
