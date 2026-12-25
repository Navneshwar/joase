def collecting_numbers(numbers):
    place = {value: index for index, value in enumerate(numbers)}
    rounds = 0
    for value in range(2, len(numbers) + 1):
        # The next number lies behind us, so a new round starts.
        if place[value] < place[value - 1]:
            rounds += 1
    return rounds
