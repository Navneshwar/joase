def joint_ranking(a, b, k):
    if len(a) > len(b):
        a, b = b, a
    # Take i times from a and k - i from b.
    low, high = max(0, k - len(b)), min(k, len(a))
    while low < high:
        i = (low + high) // 2
        if a[i] < b[k - i - 1]:
            low = i + 1
        else:
            high = i
    last_a = a[low - 1] if low > 0 else -inf
    last_b = b[k - low - 1] if k - low > 0 else -inf
    return min(last_a, last_b)
