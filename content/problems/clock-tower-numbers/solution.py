def clock_tower_numbers(number):
    symbols = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
               (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    text = ""
    for value, symbol in symbols:
        # Take the largest symbol as often as it fits.
        text += symbol * (number // value)
        number %= value
    return text
