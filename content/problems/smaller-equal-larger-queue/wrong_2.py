def smaller_equal_larger_queue(numbers, pivot):
    smaller, equal, larger = [], [], []
    for number in numbers:
        if number < pivot:
            smaller.append(number)
        elif number == pivot:
            equal.append(number)
        else:
            larger.append(number)
    return smaller + larger + equal
