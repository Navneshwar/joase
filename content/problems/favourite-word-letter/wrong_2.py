def favourite_word_letter(text, banned):
    count = Counter(word for word in text.lower().split() if word not in banned)
    return max(count, key=count.get)
