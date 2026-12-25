def phone_words(digits):
    keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
    texts = [""] if digits else []
    for digit in digits:
        texts = [text + letter for text in texts for letter in keys[digit]]
    return texts
