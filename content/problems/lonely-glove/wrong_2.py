def lonely_glove(gloves):
    left, right = 0, len(gloves) - 1
    while left < right:
        middle = (left + right) // 2
        # Compare from the first place of a pair, which is even.
        if middle % 2 == 1:
            middle -= 1
        if gloves[middle] == gloves[middle + 1]:
            left = middle + 1
        else:
            right = middle
    return gloves[left]
