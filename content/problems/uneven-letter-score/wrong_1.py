def uneven_letter_score(text):
    total = 0
    for start in range(len(text)):
        count = Counter(text)
        # Let the piece grow by one letter at a time.
        for letter in text[start:]:
            count[letter] += 1
            total += max(count.values()) - min(count.values())
    return total
