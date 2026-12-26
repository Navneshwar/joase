def carousel_with_twins(horses, number):
    left, right = 0, len(horses) - 1
    while left <= right:
        middle = (left + right) // 2
        if horses[middle] == number:
            return True
        if horses[left] == horses[middle] == horses[right]:
            # Equal ends hide where the break is, so step inward.
            left += 1
            right -= 1
        elif horses[left] <= horses[middle]:
            if horses[left] <= number < horses[middle]:
                right = middle - 1
            else:
                left = middle + 1
        elif horses[middle] < number <= horses[right]:
            left = middle + 1
        else:
            right = middle - 1
    return False
