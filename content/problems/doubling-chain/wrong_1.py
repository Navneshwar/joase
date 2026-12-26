def doubling_chain(n):
    # Such a number has a single 1 in binary, and n - 1 flips it and all below.
    return n & (n - 1) == 0
