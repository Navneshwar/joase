def shopping_sum(text):
    parts = []
    number, sign = 0, "+"
    for c in text + "+":
        if c.isdigit():
            number = number * 10 + int(c)
        elif c != " ":
            # The sign before the number says what to do with it.
            if sign == "+":
                parts.append(number)
            elif sign == "-":
                parts.append(-number)
            elif sign == "*":
                parts.append(parts.pop() * number)
            else:
                parts.append(int(parts.pop() / number))
            number, sign = 0, c
    return sum(parts)
