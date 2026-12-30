def extra_letter_stamp(before, after):
    code = 0
    # Equal letters cancel each other with XOR.
    for letter in before + after:
        code ^= ord(letter)
    return chr(code)
