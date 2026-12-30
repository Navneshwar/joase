def strange_alphabet_list(words, alphabet):
    return all(alphabet.index(a[0]) <= alphabet.index(b[0]) for a, b in zip(words, words[1:]))
