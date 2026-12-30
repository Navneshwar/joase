def clear_the_chess_pawns(stones):
    boss = {}
    def find(x):
        boss.setdefault(x, x)
        while boss[x] != x:
            boss[x] = boss[boss[x]]
            x = boss[x]
        return x
    for row, column in stones:
        # ~column is negative, so it is never the same as a row.
        boss[find(row)] = find(~column)
    # In every connected group exactly one stone stays.
    return len(stones) - len({find(row) for row, _ in stones})
