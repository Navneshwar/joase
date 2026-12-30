def one_digit_left(number):
    if number == 0:
        return 0
    # A number and the sum of its digits leave the same rest when divided by 9.
    return number % 9
