def secret_alphabet(plain, secret):
    code, taken = {}, {}
    for a, b in zip(plain, secret):
        # The rule has to hold in both directions.
        if code.setdefault(a, b) != b or taken.setdefault(b, a) != a:
            return False
    return True
