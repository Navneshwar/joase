def words_hidden_in_order(text, words):
    return sum(not Counter(word) - Counter(text) for word in words)
