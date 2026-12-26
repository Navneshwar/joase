def word_built_by_letters(words):
    built = {""}
    best = ""
    # In sorted order every beginning comes before the longer word.
    for word in sorted(words):
        if word[:-1] in built:
            built.add(word)
            if len(word) >= len(best):
                best = word
    return best
