def roman_year(numeral):
    value = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    for i, letter in enumerate(numeral):
        if i + 1 < len(numeral) and value[letter] < value[numeral[i + 1]]:
            total += value[letter]
        else:
            total += value[letter]
    return total
