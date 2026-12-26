def packing_crew_score(crew, limit):
    fastest = []
    total = best = 0
    for speed,accuracy in sorted(crew,key=lambda p:-p[1]):
        heapq.heappush(fastest,speed)
        total += speed
        if len(fastest)>limit:
            total -= heapq.heappop(fastest)
        best = max(best,total*accuracy)
    return best % 1000000007
