def words_hidden_in_order(text, words):
    return sum(word in text for word in words)
