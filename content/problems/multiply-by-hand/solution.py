def multiply_by_hand(first, second):
    digits = [0] * (len(first) + len(second))
    for i, a in enumerate(reversed(first)):
        for j, b in enumerate(reversed(second)):
            digits[i + j] += int(a) * int(b)
            # Keep one digit here and pass on the rest.
            digits[i + j + 1] += digits[i + j] // 10
            digits[i + j] %= 10
    text = "".join(map(str, reversed(digits)))
    return text.lstrip("0") or "0"
