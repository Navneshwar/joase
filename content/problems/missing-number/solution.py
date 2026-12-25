def missing_number(n, numbers):
    # The full sum minus what is there.
    return n * (n + 1) // 2 - sum(numbers)
