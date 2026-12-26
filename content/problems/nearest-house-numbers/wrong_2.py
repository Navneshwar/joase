def nearest_house_numbers(houses, count, here):
    # Search for the first house of the group, not for one house.
    left, right = 0, len(houses) - 1 - count
    while left < right:
        middle = (left + right) // 2
        if here - houses[middle] > houses[middle + count] - here:
            left = middle + 1
        else:
            right = middle
    return houses[left:left + count]
