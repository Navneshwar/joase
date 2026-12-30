def letter_set_kits(words, kits):
    # For each letter, only the kit that needs it most counts.
    need = Counter()
    for kit in kits:
        need |= Counter(kit)
    result = []
    for text in words:
        have = Counter(text)
        if all(have[letter] >= count for letter, count in need.items()):
            result.append(text)
    return result
