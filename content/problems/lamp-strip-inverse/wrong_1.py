def lamp_strip_inverse(number):
    width = number.bit_length()
    mask = (1 << width) - 1
    return number ^ mask
