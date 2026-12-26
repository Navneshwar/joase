def cheapest_kit_pairs(bases, caps, count):
    if not caps:
        return []
    heap = [(bases[i]+caps[0],i,0) for i in range(min(1,count,len(bases)))]
    heapq.heapify(heap)
    pairs = []
    while heap and len(pairs)<count:
        cost,i,j = heapq.heappop(heap)
        pairs.append([i,j])
        if j+1 < len(caps):
            heapq.heappush(heap,(bases[i]+caps[j+1],i,j+1))
    return pairs
