def take_off_the_coat(text):
    depth = 0
    inside = []
    for bracket in text:
        if bracket == ")":
            depth -= 1
        # At depth 0 the bracket belongs to an outer shell.
        if depth > 0:
            inside.append(bracket)
        if bracket == "(":
            depth += 1
    return "".join(inside)
