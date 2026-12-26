def three_copies_and_one(stamps):
    result = 0
    for stamp in stamps:
        result ^= stamp
    return result
