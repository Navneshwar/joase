def conductor_letter_order(order, text):
    count = Counter(text)
    result = "".join(letter for letter in order if letter in count)
    return result + "".join(letter for letter in text if letter not in order)
