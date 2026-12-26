def ranked_glaze_trays(trays, rank):
    heap = [(row[0],i,0) for i,row in enumerate(trays)]
    heapq.heapify(heap)
    for step in range(max(1,rank-1)):
        value,i,j = heapq.heappop(heap)
        if j+1 < len(trays[i]):
            heapq.heappush(heap,(trays[i][j+1],i,j+1))
    return value
