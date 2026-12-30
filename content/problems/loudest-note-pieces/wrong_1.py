def loudest_note_pieces(notes, k):
    loudest = max(notes)
    pieces = count = start = 0
    for note in notes:
        count += note == loudest
        while count >= k:
            count -= notes[start] == loudest
            start += 1
        # Every start before this place gives a piece with enough of them.
        pieces += 1 if start else 0
    return pieces
