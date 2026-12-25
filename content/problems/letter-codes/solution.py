def letter_codes(digits):
    before, ways = 0, 1
    for i in range(len(digits)):
        current = 0
        if digits[i] != "0":
            current += ways
        # The last two digits form one letter.
        if i and "10" <= digits[i - 1:i + 1] <= "26":
            current += before
        before, ways = ways, current
    return ways
