def word_starts_with(sentence, start):
    for place, word in enumerate(sentence.split()):
        if word.startswith(start):
            return place
    return -1
