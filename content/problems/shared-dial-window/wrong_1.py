def shared_dial_window(channels):
    if not channels or any(not row for row in channels):
        return []
    heap = [(row[0],i,0) for i,row in enumerate(channels)]
    heapq.heapify(heap)
    high = max(row[0] for row in channels)
    answer = [heap[0][0],high]
    while True:
        low,i,j = heapq.heappop(heap)
        if high-low <= answer[1]-answer[0]:
            answer = [low,high]
        if j+1 == len(channels[i]):
            return answer
        value = channels[i][j+1]
        high = max(high,value)
        heapq.heappush(heap,(value,i,j+1))
