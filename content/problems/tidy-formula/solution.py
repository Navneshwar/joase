def tidy_formula(text):
    # Each finished part is stored with its weakest sign: 1 for + -, 2 for * /, 3 for a single letter.
    parts, signs = [], []
    strength = {"+": 1, "-": 1, "*": 2, "/": 2}
    def join():
        sign = signs.pop()
        right, weak_right = parts.pop()
        left, weak_left = parts.pop()
        power = strength[sign]
        if weak_left < power:
            left = "(" + left + ")"
        if weak_right < power or weak_right == power and sign in "-/":
            right = "(" + right + ")"
        parts.append((left + sign + right, power))
    for c in text:
        if c.isalpha():
            parts.append((c, 3))
        elif c == "(":
            signs.append(c)
        elif c == ")":
            while signs[-1] != "(":
                join()
            signs.pop()
        else:
            while signs and signs[-1] != "(" and strength[signs[-1]] >= strength[c]:
                join()
            signs.append(c)
    while signs:
        join()
    return parts[0][0]
