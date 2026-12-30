def rain_on_the_roof_grid(roof):
    turned = list(zip(*roof))
    total = 0
    for i in range(1, len(roof) - 1):
        for j in range(1, len(roof[0]) - 1):
            wall = min(max(roof[i][:j]), max(roof[i][j + 1:]), max(turned[j][:i]), max(turned[j][i + 1:]))
            total += max(0, wall - roof[i][j])
    return total
