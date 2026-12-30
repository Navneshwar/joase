def forbidden_letters(text, broken):
    bad = set(broken)
    return "".join(c for c in text if c not in bad)
