def finish_the_necklace(have, want):
    found = 0
    for letter in have:
        if found < len(want) and letter == want[found]:
            found += 1
    # Whatever is not found yet has to be added.
    return len(want) - found
