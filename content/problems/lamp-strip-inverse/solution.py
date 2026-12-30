def lamp_strip_inverse(number):
    width = max(1, number.bit_length())
    mask = (1 << width) - 1
    return number ^ mask
