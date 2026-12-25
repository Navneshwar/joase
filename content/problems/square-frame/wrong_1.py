def square_frame(sticks):
    total = sum(sticks)
    if total % 4 or len(sticks) < 4:
        return False
    side = total // 4
    # Long sticks first: they fail early.
    order = sorted(sticks, reverse=True)
    sides = [0] * 4

    def lay(i):
        if i == len(order):
            return True
        tried = set()
        for k in range(4):
            if sides[k] + order[i] <= side and sides[k] not in tried:
                tried.add(sides[k])
                sides[k] += order[i]
                if lay(i + 1):
                    return True
                sides[k] -= order[i]
        return False

    return order[0] <= side
