def polite_numbers(low, high):
    def polite(number):
        rest = number
        while rest:
            rest, digit = divmod(rest, 10)
            if digit == 0 or number % digit:
                return False
        return True
    return [number for number in range(low, high + 1) if polite(number)]
