def hidden_copies(text, word):
    ways = [1] + [0] * len(word)
    for letter in text:
        # Go backwards, so that this letter is used once.
        for j in range(len(word), 0, -1):
            if word[j - 1] == letter:
                ways[j] += ways[j - 1]
    return ways[-1]
