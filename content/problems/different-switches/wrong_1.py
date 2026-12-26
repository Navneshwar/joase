def different_switches(a, b):
    # Xor has a 1 exactly where the digits differ.
    different = abs(a - b)
    count = 0
    while different:
        count += different & 1
        different >>= 1
    return count
