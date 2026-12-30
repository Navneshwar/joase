def double_the_zeros(numbers):
    for i in range(len(numbers)):
        if numbers[i] == 0:
            numbers.insert(i, 0)
            numbers.pop()
