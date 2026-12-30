def magnet_letters_fridge(words, letters):
    return sum(len(w) for w in words if set(w) <= set(letters))
