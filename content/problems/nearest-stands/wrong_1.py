def nearest_stands(stands, k):
    heap = [(abs(x) + abs(y), x, y) for x, y in stands]
    heapify(heap)
    nearest = []
    for _ in range(k):
        _, x, y = heappop(heap)
        nearest.append([x, y])
    return nearest
