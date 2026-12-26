def mix_the_paint(paints, wanted):
    return all(any(p[i] == wanted[i] for p in paints) for i in range(3))
