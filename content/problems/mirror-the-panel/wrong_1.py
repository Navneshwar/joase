def mirror_the_panel(panel):
    mirrored = 0
    while panel:
        # Push the last digit of panel to the end of mirrored.
        mirrored = mirrored * 2 + panel % 2
        panel //= 2
    return mirrored
