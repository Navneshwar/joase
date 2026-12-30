def secret_letter_number(text, k):
    digits = "".join(str(ord(letter) - ord("a") + 1) for letter in text)
    for _ in range(k - 1):
        digits = str(sum(int(digit) for digit in digits))
    return int(digits)
