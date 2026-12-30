def two_words_one_mirror(words):
    place = {word: i for i, word in enumerate(words)}
    pairs = []
    for i, word in enumerate(words):
        for cut in range(len(word) + 1):
            front, back = word[:cut], word[cut:]
            # The other word must be the mirror of one part, and the rest a mirror in itself.
            if back == back[::-1]:
                j = place.get(front[::-1], i)
                if j != i:
                    pairs.append([i, j])
            # With cut 0 this would find the same pair twice.
            if cut and front == front[::-1]:
                j = place.get(back[::-1], i)
                if j != i:
                    pairs.append([j, i])
    return pairs
