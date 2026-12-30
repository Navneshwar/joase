def only_two_three_five(n):
    numbers = [1]
    two = three = five = 0
    while len(numbers) < n:
        a, b, c = numbers[two] * 2, numbers[three] * 3, numbers[five] * 5
        following = min(a, b, c)
        numbers.append(following)
        if following == a:
            two += 1
        elif following == b:
            three += 1
        else:
            five += 1
    return numbers[-1]
