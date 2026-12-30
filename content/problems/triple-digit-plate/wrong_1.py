def triple_digit_plate(digits):
    best = ""
    for i in range(len(digits) - 3):
        part = digits[i:i + 3]
        # Texts of the same length compare like numbers.
        if part[0] == part[1] == part[2] and part > best:
            best = part
    return best
