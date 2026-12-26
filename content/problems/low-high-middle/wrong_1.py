def low_high_middle(sea):
    waiting = []
    middle = -inf
    for height in reversed(sea):
        # middle has something higher between it and this moment.
        if height <= middle:
            return True
        while waiting and waiting[-1] < height:
            middle = waiting.pop()
        waiting.append(height)
    return False
