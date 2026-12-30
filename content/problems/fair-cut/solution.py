def fair_cut(brackets):
    opened, closing = 0, brackets.count(")")
    for i, c in enumerate(brackets):
        if opened == closing:
            return i
        if c == "(":
            opened += 1
        else:
            closing -= 1
    return len(brackets)
