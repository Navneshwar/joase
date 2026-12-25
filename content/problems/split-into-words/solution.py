def split_into_words(text, words):
    known = set(words)
    longest = max(map(len, known), default=0)
    # fits[i]: the first i letters can be split.
    fits = [True] + [False] * len(text)
    for end in range(1, len(text) + 1):
        for start in range(max(0, end - longest), end):
            if fits[start] and text[start:end] in known:
                fits[end] = True
                break
    return fits[-1]
