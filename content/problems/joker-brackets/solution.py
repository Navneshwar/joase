def joker_brackets(text):
    # The number of open brackets can be anything from low to high.
    low = high = 0
    for c in text:
        low += 1 if c == "(" else -1
        high += -1 if c == ")" else 1
        if high < 0:
            return False
        low = max(low, 0)
    return low == 0
