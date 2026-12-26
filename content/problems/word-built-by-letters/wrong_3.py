def word_built_by_letters(words):
    return max(sorted(words), key=len, default="")
