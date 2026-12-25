def pattern_match(text, pattern):
    # fits[j]: the text so far matches the first j signs of the pattern.
    fits = [True] + [False] * len(pattern)
    for j in range(2, len(pattern) + 1):
        fits[j] = pattern[j - 1] == "*" and fits[j - 2]
    for letter in text:
        before, fits = fits, [False] * (len(pattern) + 1)
        for j in range(1, len(pattern) + 1):
            sign = pattern[j - 1]
            if sign == "*":
                # Zero times, or once more.
                fits[j] = fits[j - 2] or (before[j] and pattern[j - 2] in (letter, "."))
            else:
                fits[j] = before[j - 1] and sign in (letter, ".")
    return fits[-1]
