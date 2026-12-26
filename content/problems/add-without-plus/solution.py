def add_without_plus(a, b):
    mask = 0xFFFFFFFF
    while b & mask:
        # Xor adds without carrying. The shared ones are the carry.
        carry = (a & b) << 1
        a = a ^ b
        b = carry
    a &= mask
    # The highest of the 32 digits marks a negative number.
    return a if a <= mask >> 1 else ~(a ^ mask)
