def matching_machine_runs(first, second):
    lengths = [0]*(len(second)+1)
    best = 0
    for code in first:
        for j in range(len(second),0,-1):
            lengths[j] = lengths[j-1]+1 if code == second[j-1] else lengths[j]
            best = max(best,lengths[j])
    return best
