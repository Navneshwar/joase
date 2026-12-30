def upside_down_digits(n):
    turn = {"2": "5", "5": "2", "6": "9", "9": "6"}
    shown = "".join(turn.get(digit, digit) for digit in str(n))
    return n + int(shown)
