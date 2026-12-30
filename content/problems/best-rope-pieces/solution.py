def best_rope_pieces(n):
    # best[k] is the largest product for k metres, cut at least once.
    best = [0] * (n + 1)
    for size in range(2, n + 1):
        for first in range(1, size):
            rest = size - first
            # The rest can stay in one piece or be cut again.
            best[size] = max(best[size], first * rest, first * best[rest])
    return best[n]
