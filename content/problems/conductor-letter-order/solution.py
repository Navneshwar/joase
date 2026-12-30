def conductor_letter_order(order, text):
    count = Counter(text)
    result = "".join(letter * count[letter] for letter in order)
    return result + "".join(letter for letter in text if letter not in order)
