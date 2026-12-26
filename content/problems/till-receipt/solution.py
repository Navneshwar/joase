def till_receipt(text):
    total, sign, number = 0, 1, 0
    outside = []
    for c in text:
        if c.isdigit():
            number = number * 10 + int(c)
        elif c in "+-":
            total += sign * number
            number = 0
            sign = 1 if c == "+" else -1
        elif c == "(":
            # Remember the sum so far and the sign before the bracket.
            outside.append((total, sign))
            total, sign = 0, 1
        elif c == ")":
            total += sign * number
            number = 0
            before, sign_before = outside.pop()
            total = before + sign_before * total
    return total + sign * number
