def double_the_zeros(numbers):
    new = []
    for number in numbers:
        new += [0, 0] if number == 0 else [number]
    numbers = new[:len(numbers)]
