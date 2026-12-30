def words_inside_words(words):
    found = []
    for i, small in enumerate(words):
        if any(large.startswith(small) for j, large in enumerate(words) if i != j):
            found.append(small)
    return found
