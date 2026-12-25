def mirror_pieces(text):
    result, pieces = [], []

    def cut(start):
        if start == len(text):
            result.append(pieces[:])
            return
        for end in range(start + 1, len(text) + 1):
            piece = text[start:end]
            if piece == piece[::-1]:
                pieces.append(piece)
                cut(end)
                pieces.pop()

    cut(0)
    return result
