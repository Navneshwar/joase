def no_letter_twice_banner(parts):
    used = set()
    for part in parts:
        if len(set(part)) == len(part) and not used & set(part):
            used |= set(part)
    return len(used)
