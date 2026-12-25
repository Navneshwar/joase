def carousel_start(numbers):
    low, high = 0, len(numbers) - 1
    while low < high:
        middle = (low + high) // 2
        if numbers[middle] > numbers[high]:
            # The drop is somewhere after the middle.
            low = middle + 1
        else:
            high = middle
    return numbers[low]
