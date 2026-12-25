def stick_divisions(lengths):
    heap = list(lengths)
    heapify(heap)
    cost = 0
    while len(heap) > 2:
        # Work backwards: glue the two shortest pieces.
        joined = heappop(heap) + heappop(heap)
        cost += joined
        heappush(heap, joined)
    return cost
