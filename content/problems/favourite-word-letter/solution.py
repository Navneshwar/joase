def favourite_word_letter(text, banned):
    # Everything that is no letter becomes a space.
    clean = "".join(c.lower() if c.isalpha() else " " for c in text)
    count = Counter(word for word in clean.split() if word not in banned)
    return max(count, key=count.get)
