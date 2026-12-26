def guess_the_number(n, secret):
    low, high = 1, n
    guesses = []
    while True:
        middle = (low + high) // 2
        guesses.append(middle)
        if middle == secret:
            return guesses
        # Every answer rules out half of the numbers, and the guess itself.
        if middle < secret:
            low = middle + 1
        else:
            high = middle - 1
