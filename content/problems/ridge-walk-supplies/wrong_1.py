def ridge_walk_supplies(heights, pegs, ladders):
    reserved = []
    for i in range(1,len(heights)):
        rise = heights[i]-heights[i-1]
        if rise>0:
            heapq.heappush(reserved,rise)
            if len(reserved)>ladders:
                pegs -= heapq.heappop(reserved)
            if pegs<=0:
                return i-1
    return len(heights)-1
