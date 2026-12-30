def opposite_switchboard(number):
    # The mask has a 1 for every bit of the number.
    mask = (1 << number.bit_length() + 1) - 1
    return number ^ mask
