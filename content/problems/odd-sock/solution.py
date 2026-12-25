def odd_sock(socks):
    odd = 0
    for sock in socks:
        # Equal numbers cancel each other out.
        odd ^= sock
    return odd
