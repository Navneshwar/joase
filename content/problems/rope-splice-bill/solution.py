def rope_splice_bill(lengths):
    ropes = lengths[:]
    heapq.heapify(ropes)
    bill = 0
    while len(ropes)>1:
        joined = heapq.heappop(ropes)+heapq.heappop(ropes)
        bill += joined
        heapq.heappush(ropes,joined)
    return bill
