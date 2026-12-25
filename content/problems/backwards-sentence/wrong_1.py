def backwards_sentence(text):
    words = []
    word = ""
    for letter in text + " ":
        if letter != " ":
            word += letter
        else:
            words.append(word)
            word = ""
    return " ".join(reversed(words))
