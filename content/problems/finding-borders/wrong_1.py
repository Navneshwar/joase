def finding_borders(text):
    fall = [0] * len(text)
    k = 0
    for i in range(1, len(text)):
        while k and text[i] != text[k]:
            k = fall[k - 1]
        k += text[i] == text[k]
        fall[i] = k
    # A border of the longest border is a border as well.
    borders = []
    k = fall[-1]
    if k:
        borders.append(k)
    return borders[::-1]
