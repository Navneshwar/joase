def count_best_staircases(heights):
    length = [1] * len(heights)
    ways = [1] * len(heights)
    for i, height in enumerate(heights):
        for j in range(i):
            if heights[j] < height:
                if length[j] + 1 > length[i]:
                    length[i], ways[i] = length[j] + 1, ways[j]
                elif length[j] + 1 == length[i]:
                    ways[i] += ways[j]
    longest = max(length)
    return sum(w for size, w in zip(length, ways) if size == longest)
