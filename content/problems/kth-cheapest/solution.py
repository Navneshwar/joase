def kth_cheapest(prices, k):
    # The heap keeps the k smallest prices, the largest of them on top.
    heap = []
    for price in prices:
        heappush(heap, -price)
        if len(heap) > k:
            heappop(heap)
    return -heap[0]
