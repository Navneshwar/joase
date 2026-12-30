def words_made_of_words(words):
    known = set()
    found = []
    def fits(text):
        # possible[i] says if the first i letters can be put together.
        possible = [True] + [False] * len(text)
        for end in range(1, len(text) + 1):
            possible[end] = any(possible[start] and text[start:end] in known for start in range(end))
        return possible[-1]
    # Short words first, so known holds only words that can be a part.
    for text in sorted(words, key=len):
        if fits(text):
            found.append(text)
        known.add(text)
    return found
