def cinema_row_numbers(name):
    number = 0
    for letter in name:
        # Moving one place to the left makes a letter worth 26 times more.
        number = number * 26 + ord(letter) - ord("A") + 1
    return number
