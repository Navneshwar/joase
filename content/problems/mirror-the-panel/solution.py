def mirror_the_panel(panel):
    mirrored = 0
    for _ in range(32):
        # Push the last digit of panel to the end of mirrored.
        mirrored = mirrored * 2 + panel % 2
        panel //= 2
    return mirrored
