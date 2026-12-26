def steady_reading_chain(readings):
    ends = [{} for _ in readings]
    best = min(1,len(readings))
    for j,value in enumerate(readings):
        for i in range(j):
            diff = abs(value-readings[i])
            size = ends[i].get(diff,1)+1
            ends[j][diff] = max(ends[j].get(diff,0),size)
            best = max(best,size)
    return best
