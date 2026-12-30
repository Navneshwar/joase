def twice_as_heavy_before(weights):
    def count(part):
        if len(part) < 2:
            return part, 0
        middle = len(part) // 2
        left, a = count(part[:middle])
        right, b = count(part[middle:])
        pairs, j = a + b, 0
        # Both halves are sorted, so j only moves forward.
        for weight in left:
            while j < len(right) and weight >= 2 * right[j]:
                j += 1
            pairs += j
        return sorted(left + right), pairs
    return count(weights)[1]
