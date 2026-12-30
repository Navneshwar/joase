def market_stall_pair(ratings):
    best_left = ratings[0]
    answer = ratings[0] + ratings[1] - 1
    for right in range(1, len(ratings)):
        # Separate the score into a left contribution and a right contribution.
        answer = max(answer, best_left + ratings[right] - right)
        best_left = max(best_left, ratings[right] - right)
    return answer
