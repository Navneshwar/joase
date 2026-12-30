def mirror_words_of_three(text):
    total = 0
    for letter in set(text):
        # The widest frame holds every letter that can stand in the middle.
        first, last = text.find(letter), text.find(letter, first + 1)
        total += len(set(text[first + 1:last]))
    return total
