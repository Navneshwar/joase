def carousel_seat(numbers, wanted):
    low, high = 0, len(numbers) - 1
    while low <= high:
        middle = (low + high) // 2
        if numbers[middle] == wanted:
            return middle
        if numbers[low] <= numbers[middle]:
            # The left half is in plain order.
            if numbers[low] <= wanted < numbers[middle]:
                high = middle - 1
            else:
                low = middle + 1
        elif numbers[middle] < wanted <= numbers[high]:
            low = middle + 1
        else:
            high = middle - 1
    return -1
