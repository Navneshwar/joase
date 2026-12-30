def count_the_spoken_words(text):
    words = 0
    before = " "
    for c in text:
        # A word starts where a space ends.
        if c != " " and before == " ":
            words += 1
        before = c
    return words
