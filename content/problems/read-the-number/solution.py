def read_the_number(text):
    i, n = 0, len(text)
    while i < n and text[i] == " ":
        i += 1
    sign = 1
    if i < n and text[i] in "+-":
        sign = -1 if text[i] == "-" else 1
        i += 1
    number = 0
    while i < n and text[i] in "0123456789":
        number = number * 10 + int(text[i])
        i += 1
    return max(-2147483648, min(2147483647, sign * number))
