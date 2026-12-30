def few_vowels_in_a_row(n, k):
    mod = 1000000007
    # ways[v] counts the words that end with exactly v vowels in a row.
    ways = [1] + [0] * (k + 1)
    for _ in range(n):
        consonant = sum(ways) * 21 % mod
        ways = [consonant] + [count * 5 % mod for count in ways[:-1]]
    return sum(ways) % mod
