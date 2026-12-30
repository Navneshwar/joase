def sunset_view_count(scores):
    records = 0
    best = -inf
    for score in scores:
        if score >= best:
            records += 1
            best = score
    return records
