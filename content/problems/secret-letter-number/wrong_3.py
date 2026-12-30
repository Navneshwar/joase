def secret_letter_number(text, k):
    number = sum(ord(c) - 96 for c in text)
    for _ in range(k - 1):
        number = sum(map(int, str(number)))
    return number
