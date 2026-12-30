def stamp_ink_count(wanted, strip):
    inks = set(wanted)
    return sum(ink in inks for ink in set(strip))
