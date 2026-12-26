def gallery_strides(height):
    previous, current = 0, 1
    for step in range(height):
        previous, current = current, previous + current
    return current
