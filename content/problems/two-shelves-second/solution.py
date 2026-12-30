def two_shelves_second(weights):
    def second(shelf):
        first = next_one = -inf
        for weight in shelf:
            if weight > first:
                first, next_one = weight, first
            elif weight > next_one:
                next_one = weight
        return next_one
    return second(weights[::2]) + second(weights[1::2])
