def turn_every_second_block(text, k):
    chars = list(text)
    for start in range(0, len(chars) - k + 1, 2 * k):
        # A slice that is too long simply ends at the last character.
        chars[start:start + k] = chars[start:start + k][::-1]
    return "".join(chars)
