def three_glaze_samples(shades, a, b, c):
    count = 0
    for j, middle in enumerate(shades):
        for i in range(j):
            if abs(shades[i] - middle) > a:
                continue
            for k in range(j + 1, len(shades)):
                if abs(middle - shades[k]) <= b and abs(shades[i] - shades[k]) <= c:
                    count += 1
    return count
