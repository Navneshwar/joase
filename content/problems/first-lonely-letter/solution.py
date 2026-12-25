def first_lonely_letter(text):
    count = {}
    for letter in text:
        count[letter] = count.get(letter, 0) + 1
    for i, letter in enumerate(text):
        if count[letter] == 1:
            return i
    return -1
