def mirror_and_negative(picture):
    return [[1 - pixel for pixel in reversed(row)] for row in reversed(picture)]
