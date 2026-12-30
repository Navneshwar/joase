def folded_paper_layers(n):
    # One single 1 bit, and a rest of 1 when divided by 3.
    return n > 0 and n & (n - 1) == 0 and n % 3 == 1
