def quieter_followers(levels):
    counts = [0] * len(levels)
    def sort_indices(start, stop):
        if stop - start == 1:
            return [start]
        mid = (start + stop) // 2
        left = sort_indices(start, mid)
        right = sort_indices(mid, stop)
        merged = []
        j = 0
        for i in left:
            while j < len(right) and levels[right[j]] <= levels[i]:
                merged.append(right[j])
                j += 1
            # The first j readings in the right half are all lower.
            counts[i] += j
            merged.append(i)
        merged.extend(right[j:])
        return merged
    sort_indices(0, len(levels))
    return counts
