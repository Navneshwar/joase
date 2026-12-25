def wax_twins(marks):
    tray = []
    for seal in marks:
        # Only seals that survived can match the next seal.
        if tray and tray[-1] == seal:
            tray.pop()
        else:
            tray.append(seal)
    # Joining preserves their order in the tray.
    return "".join(tray)
