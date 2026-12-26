def shared_by_the_range(low, high):
    dropped = 0
    # Digits at the end change inside the range, so they become 0.
    while low != high:
        low >>= 1
        high >>= 1
        dropped += 1
    return low << dropped
