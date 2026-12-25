def backwards_sentence(text):
    words = []
    word = ""
    for letter in text + " ":
        if letter != " ":
            word += letter
        elif word:
            words.append(word)
            word = ""
    return " ".join(reversed(words))
