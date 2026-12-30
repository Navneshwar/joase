def extra_letter_stamp(before, after):
    return next(c for c in after if c not in before) if set(after) - set(before) else after[-1]
