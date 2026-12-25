def string_matching(text, pattern):
    # fall[i]: how much still matches when letter i + 1 fails.
    fall = [0] * len(pattern)
    k = 0
    for i in range(1, len(pattern)):
        while k and pattern[i] != pattern[k]:
            k = fall[k - 1]
        k += pattern[i] == pattern[k]
        fall[i] = k
    count = k = 0
    for letter in text:
        while k and (k == len(pattern) or letter != pattern[k]):
            k = fall[k - 1]
        k += letter == pattern[k]
        count += k == len(pattern)
    return count
