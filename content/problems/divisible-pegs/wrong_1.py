def divisible_pegs(n):
    fits = [[v for v in range(1,n+1) if pos % v == 0 and v % pos == 0]
            for pos in range(1,n+1)]
    # Fill restrictive pegs first to cut off impossible placements early.
    fits.sort(key=len)
    used = set()
    def count(i):
        if i == n:
            return 1
        total = 0
        for v in fits[i]:
            if v not in used:
                used.add(v)
                total += count(i+1)
                used.remove(v)
        return total
    return count(0)
