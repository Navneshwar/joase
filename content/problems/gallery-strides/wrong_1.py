def gallery_strides(height):
    previous, current = 1, 1
    for step in range(height):
        previous, current = current, previous + current
    return current
