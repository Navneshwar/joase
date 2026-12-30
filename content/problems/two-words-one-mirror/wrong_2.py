def two_words_one_mirror(words):
    place = {word: i for i, word in enumerate(words)}
    return [[i, place[w[::-1]]] for i, w in enumerate(words) if place.get(w[::-1], i) != i]
