def water_cart_stops(distance, water, wells):
    reach = water
    available = []
    i = stops = 0
    while reach < distance:
        while i<len(wells) and wells[i][0]<=reach:
            heapq.heappush(available,-wells[i][1])
            i += 1
        if not available:
            return -1
        reach -= heapq.heappop(available)
        stops += 1
    return stops
