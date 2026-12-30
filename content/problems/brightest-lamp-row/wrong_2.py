def brightest_lamp_row(numbers):
    # AND never makes a number larger, so the largest number itself is the best value.
    best = max(numbers)
    longest = run = 0
    for number in numbers:
        run = run + 1 if number == best else run
        longest = max(longest, run)
    return longest
