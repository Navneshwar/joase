def mix_the_paint(paints, wanted):
    reached = [False] * 3
    for paint in paints:
        # A paint with too much of any colour would spoil the mix.
        if all(have <= want for have, want in zip(paint, wanted)):
            for i in range(3):
                reached[i] = reached[i] or paint[i] == wanted[i]
    return all(reached)
