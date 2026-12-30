def marble_off_the_table(rows, columns, moves, r, c):
    mod = 1000000007
    ways = {(r, c): 1}
    fallen = 0
    for _ in range(moves):
        after = defaultdict(int)
        for (a, b), count in ways.items():
            for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= x < rows and 0 <= y < columns:
                    after[x, y] = (after[x, y] + count) % mod
                else:
                    fallen = (fallen + count) % mod
        ways.update(after)
    return fallen
