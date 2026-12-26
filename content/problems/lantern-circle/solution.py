def lantern_circle(gains):
    if len(gains) <= 1:
        return sum(gains)
    def line(lo, hi):
        older = best = 0
        for i in range(lo, hi):
            older, best = best, max(best, older + gains[i])
        return best
    return max(line(1, len(gains)), line(0, len(gains)-1))
