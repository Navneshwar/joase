def hidden_shuffle(word, text):
    if len(word) > len(text):
        return False
    need, have = Counter(word), Counter(text[:len(word)])
    for right in range(len(word), len(text)):
        if have == need:
            return True
        have[text[right]] += 1
        have[text[right - len(word)]] -= 1
    return have == need
