def mirror_every_word(sentence):
    return " ".join(word[::-1] for word in sentence.split(" "))
