def only_two_three_five(n):
    numbers = [1]
    # Each pointer shows the number that is multiplied next by 2, 3 or 5.
    two = three = five = 0
    while len(numbers) <= n:
        following = min(numbers[two] * 2, numbers[three] * 3, numbers[five] * 5)
        numbers.append(following)
        # Move every pointer that fits, so that 6 = 2 * 3 = 3 * 2 comes only once.
        two += numbers[two] * 2 == following
        three += numbers[three] * 3 == following
        five += numbers[five] * 5 == following
    return numbers[-1]
