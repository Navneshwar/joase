def strangers_in_letters(words):
    longest = {}
    for word in words:
        # One bit for each letter of the alphabet.
        mask = 0
        for letter in word:
            mask |= 1 << (ord(letter) - 97)
        longest[mask] = max(longest.get(mask, 0), len(word))
    return max((x * y for a, x in longest.items() for b, y in longest.items() if a & b == 0), default=0)
