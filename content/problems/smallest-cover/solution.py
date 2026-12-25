def smallest_cover(text, letters):
    need = Counter(letters)
    missing = len(letters)
    left, best = 0, ""
    for right, letter in enumerate(text):
        if need[letter] > 0:
            missing -= 1
        need[letter] -= 1
        while missing == 0:
            if not best or right - left + 1 < len(best):
                best = text[left:right + 1]
            # Give the left letter back and see whether it was needed.
            need[text[left]] += 1
            if need[text[left]] > 0:
                missing += 1
            left += 1
    return best
