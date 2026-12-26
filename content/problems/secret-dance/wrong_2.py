def secret_dance(pattern, moves):
    words = moves.split()
    word_of, letter_of = {}, {}
    for letter, word in zip(pattern, words):
        # Check the link in both directions.
        if word_of.setdefault(letter, word) != word or letter_of.setdefault(word, letter) != letter:
            return False
    return True
