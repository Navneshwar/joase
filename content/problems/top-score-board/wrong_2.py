def top_score_board(k, start, added):
    # The heap holds the k best scores, the lowest of them on top.
    board = list(start)
    heapify(board)
    notes = []
    for score in added:
        heappush(board, score)
        while len(board) >= k and len(board) > 1:
            heappop(board)
        notes.append(board[0])
    return notes
