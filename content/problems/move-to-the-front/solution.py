def move_to_the_front(sign, target):
    if Counter(sign) != Counter(target):
        return -1
    # Letters that never move keep their order. They are the end of the target.
    i = len(target) - 1
    for letter in reversed(sign):
        if letter == target[i]:
            i -= 1
    return i + 1
