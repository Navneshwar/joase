def mirror_from_letters(letters):
    odd = set()
    for letter in letters:
        # A second copy completes a pair.
        if letter in odd:
            odd.remove(letter)
        else:
            odd.add(letter)
    # One letter without a partner may stand in the middle.
    return len(letters) - max(0, len(odd) - 1)
