def three_copies_and_one(stamps):
    ones = twos = 0
    for stamp in stamps:
        # A binary digit goes ones -> twos -> gone after three copies.
        ones = (ones ^ stamp) & ~twos
        twos = (twos ^ stamp) & ~ones
    return ones
