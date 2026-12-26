def two_choirs(first, second):
    order = []
    for i in range(max(len(first), len(second))):
        if i < len(first):
            order.append(first[i])
        if i < len(second):
            order.append(second[i])
    return "".join(order)
