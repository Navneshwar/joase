def words_made_of_words(words):
    pool = set(words)
    return [w for w in words if any(w[:i] in pool and w[i:] in pool for i in range(1, len(w)))]
