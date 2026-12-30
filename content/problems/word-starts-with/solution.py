def word_starts_with(sentence, start):
    for place, word in enumerate(sentence.split(), 1):
        if word.startswith(start):
            return place
    return -1
