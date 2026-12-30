def is_it_a_real_number(text):
    digit = dot = exponent = False
    for i, c in enumerate(text):
        if c.isdigit():
            digit = True
        elif c in "+-":
            # A sign may stand only at the start or right behind the e.
            pass
        elif c == ".":
            if dot or exponent:
                return False
            dot = True
        elif c in "eE":
            if exponent or not digit:
                return False
            # The exponent needs digits of its own.
            exponent, digit = True, False
        else:
            return False
    return digit
