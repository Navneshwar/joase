def same_letters(words):
    groups = {}
    for word in words:
        # Words with the same letters look alike once sorted.
        groups.setdefault("".join(sorted(word)), []).append(word)
    return list(groups.values())
