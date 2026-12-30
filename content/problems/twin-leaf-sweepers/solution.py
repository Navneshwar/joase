def twin_leaf_sweepers(yard):
    cols = len(yard[0])
    scores = {(0, cols - 1): yard[0][0] + yard[0][-1]}
    for row in yard[1:]:
        following = {}
        for (first, second), score in scores.items():
            for a in range(max(0, first-1), min(cols, first+2)):
                for b in range(max(0, second-1), min(cols, second+2)):
                    gain = row[a] + (row[b] if a != b else 0)
                    # Only the best history for a pair of columns matters.
                    following[a,b] = max(following.get((a,b), 0), score + gain)
        scores = following
    return max(scores.values())
