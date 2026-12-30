def secret_letter_number(text, k):
    digits = "".join(str(ord(letter) - ord("a")) for letter in text)
    for _ in range(k):
        digits = str(sum(int(digit) for digit in digits))
    return int(digits)
