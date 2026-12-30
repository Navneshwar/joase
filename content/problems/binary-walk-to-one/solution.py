def binary_walk_to_one(bits):
    steps = carry = 0
    # Go from the last bit to the second one. The first bit is always 1.
    for bit in reversed(bits[1:]):
        if int(bit) + carry == 1:
            # Odd: add 1 and then divide.
            steps += 2
            carry = 1
        else:
            steps += 1
    return steps + carry
