def move_to_the_front(sign, target):
    if Counter(sign) != Counter(target):
        return -1
    return sum(a != b for a, b in zip(sign, target))
