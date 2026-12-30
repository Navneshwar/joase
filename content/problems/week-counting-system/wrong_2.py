def week_counting_system(number):
    rest, digits = abs(number), ""
    while rest:
        rest, digit = divmod(rest, 7)
        # The last digit comes first, so write from right to left.
        digits = str(digit) + digits
    return "-" + digits if number < 0 else digits
