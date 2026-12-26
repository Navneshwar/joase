def pyramid_of_sums(rows):
    pyramid = [[1]]
    while len(pyramid) <= rows:
        above = pyramid[-1]
        middle = [above[i] + above[i + 1] for i in range(len(above) - 1)]
        pyramid.append([1] + middle + [1])
    return pyramid
