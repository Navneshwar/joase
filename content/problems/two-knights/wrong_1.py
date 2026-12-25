def two_knights(n):
    answer = []
    for k in range(1, n + 1):
        pairs = k * k * (k * k - 1) // 2
        # Each 2 by 3 block holds two attacking pairs.
        attacks = 2 * (k - 1) * (k - 2)
        answer.append(pairs - attacks)
    return answer
