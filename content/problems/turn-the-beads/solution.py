def turn_the_beads(beads):
    left, right = 0, len(beads) - 1
    while left < right:
        beads[left], beads[right] = beads[right], beads[left]
        left += 1
        right -= 1
