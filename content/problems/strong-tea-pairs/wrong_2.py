def strong_tea(leaves, kettles, goal):
    kettles = sorted(kettles)
    counts = []
    for leaf in leaves:
        left, right = 0, len(kettles) - 1
        while left < right:
            middle = (left + right) // 2
            if leaf * kettles[middle] >= goal:
                right = middle
            else:
                left = middle + 1
        # Every kettle from left onward is hot enough.
        counts.append(len(kettles) - left)
    return counts
