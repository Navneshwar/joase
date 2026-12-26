def next_bus_letter(lines, mine):
    left, right = 0, len(lines)
    while left < right:
        middle = (left + right) // 2
        if lines[middle] >= mine:
            right = middle
        else:
            left = middle + 1
    # left can stand just after the end. The remainder leads back to 0.
    return lines[left % len(lines)]
