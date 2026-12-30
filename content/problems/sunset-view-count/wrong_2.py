def sunset_view_count(scores):
    return sum(i == 0 or scores[i] > scores[i - 1] for i in range(len(scores)))
