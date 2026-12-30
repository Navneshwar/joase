def strange_alphabet_list(words, alphabet):
    place = {letter: i for i, letter in enumerate(alphabet)}
    # Lists are compared from left to right, and a shorter one that fits comes first.
    keys = [[place[letter] for letter in word] for word in words]
    return all(a <= b for a, b in zip(keys, keys[1:]))
