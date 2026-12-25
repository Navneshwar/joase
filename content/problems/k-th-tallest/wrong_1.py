def k_th_tallest(heights, k):
    tallest = []
    for height in heights:
        heappush(tallest, height)
        if len(tallest) >= k:
            heappop(tallest)
    # The lowest of the k tallest.
    return tallest[0]
