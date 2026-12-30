def largest_odd_lamp_row(bits):
    ones = bits.count("1")
    # One 1 goes to the end to make it odd, all others to the front.
    return "1" * (ones - 1) + "0" * (len(bits) - ones) + "1"
