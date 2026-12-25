def pick_your_toppings(toppings):
    result, chosen = [], []

    def choose(start):
        result.append(chosen[:])
        for i in range(start, len(toppings)):
            chosen.append(toppings[i])
            choose(start + 1)
            chosen.pop()

    choose(0)
    return result
