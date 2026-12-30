def upside_down_digits(n):
    shown = str(n).replace("2", "5").replace("5", "2").replace("6", "9").replace("9", "6")
    return n + int(shown)
