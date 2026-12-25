def counting_towers(heights):
    mod = 10**9 + 7
    # Towers whose top floor is one wide block, or two narrow ones.
    wide, narrow = 1, 1
    total = [0, 2]
    for _ in range(max(heights) - 1):
        wide, narrow = (2 * wide + narrow) % mod, (wide + 4 * narrow) % mod
        total.append((wide + narrow) % mod)
    return [total[height] for height in heights]
