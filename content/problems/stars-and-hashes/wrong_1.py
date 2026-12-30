def stars_and_hashes(pattern):
    balance = 0
    for sign in pattern:
        balance += 1 if sign == "*" else -1
    return abs(balance)
