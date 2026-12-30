def two_train_cars(front, back):
    # The heaviest in front and the lightest at the back change places if needed.
    i, j = len(front) - 1, 0
    if front[i] > back[j]:
        front[i], back[j] = back[j], front[i]
        i -= 1
        j += 1
    front.sort()
    back.sort()
    return [front, back]
