def turn_the_beads(beads):
    for i in range(len(beads)):
        beads[i], beads[-1 - i] = beads[-1 - i], beads[i]
