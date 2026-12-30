def words_hidden_in_order(text, words):
    # Each word waits for its next letter.
    waiting = defaultdict(list)
    for word in words:
        waiting[word[0]].append(iter(word[1:]))
    hidden = 0
    for letter in text:
        for rest in waiting.pop(letter, []):
            following = next(rest, None)
            if following is None:
                hidden += 1
            else:
                waiting[following].append(rest)
    return hidden
