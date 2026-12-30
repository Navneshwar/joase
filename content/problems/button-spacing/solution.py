def button_spacing(diameters, gap):
    seen = collections.Counter()
    pairs = 0
    for size in diameters:
        pairs += seen[size - gap] + seen[size + gap]
        seen[size] += 1
    return pairs
