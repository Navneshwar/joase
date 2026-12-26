def secret_dance(pattern, moves):
    words = moves.split()
    if len(words) != len(pattern):
        return False
    word_of, letter_of = {}, {}
    for letter, word in zip(pattern, words):
        # Check the link in both directions.
        if word_of.setdefault(letter, word) != word:
            return False
    return True
