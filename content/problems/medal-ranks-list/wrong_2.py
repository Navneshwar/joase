def medal_ranks_list(points):
    rank = {}
    # A set removes copies, so no rank is skipped.
    for value in sorted(set(points)):
        rank[value] = len(rank)
    return [rank[value] for value in points]
