def next_ticket_number(digits):
    i = len(digits) - 2
    while i >= 0 and digits[i] >= digits[i + 1]:
        i -= 1
    if i >= 0:
        j = len(digits) - 1
        while digits[j] <= digits[i]:
            j -= 1
        digits[i], digits[j] = digits[j], digits[i]
    # The tail falls from left to right. Turn it round.
    digits[i + 1:] = digits[i + 1:][::-1]
    return digits
