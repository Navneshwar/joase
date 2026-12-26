def kiln_entry_passes(days, prices):
    best = [0]*(len(days)+1)
    for i in range(len(days)-1,-1,-1):
        best[i] = min(price+best[bisect.bisect_left(days,days[i]+length+1)]
                      for price,length in zip(prices,(1,7,30)))
    return best[0]
