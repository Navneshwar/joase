def magnet_letters_fridge(words, letters):
    have = Counter(letters)
    # Subtracting counters keeps only the letters that are missing.
    return sum(len(word) for word in words if not Counter(word) - have)
