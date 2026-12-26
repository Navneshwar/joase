def all_shuffled_tags(ribbon, tag):
    size = len(tag)
    need = Counter(tag)
    window = Counter()
    starts = []
    for i, letter in enumerate(ribbon):
        window[letter] += 1
        if i >= size:
            # The window has a fixed size, so one letter leaves.
            window[ribbon[i - size]] -= 1
        if window == need:
            starts.append(i - size + 1)
    return starts
