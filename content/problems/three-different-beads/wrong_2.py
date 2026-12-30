def three_different_beads(beads):
    good = 0
    for i in range(len(beads) - 3):
        a, b, c = beads[i:i + 3]
        if a != b and b != c and a != c:
            good += 1
    return good
