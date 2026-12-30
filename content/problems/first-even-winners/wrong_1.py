def first_even_winners(numbers, k):
    winners = []
    for number in numbers:
        if number >= 0 and number % 2 == 0:
            winners.append(number)
            if len(winners) == k:
                break
    return winners
