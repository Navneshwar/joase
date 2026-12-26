def poster_from_magazine(poster, magazine):
    left = {}
    for letter in magazine:
        left[letter] = left.get(letter, 0) + 1
    for letter in poster:
        if left.get(letter, 0) == 0:
            return False
        left[letter] -= 1
    return True
