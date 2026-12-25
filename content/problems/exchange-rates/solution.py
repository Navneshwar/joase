def exchange_rates(rates, questions):
    near = defaultdict(dict)
    for a, b, value in rates:
        near[a][b] = value
        near[b][a] = 1 / value

    def ask(start, goal):
        if start not in near or goal not in near:
            return -1.0
        worth, todo = {start: 1.0}, [start]
        while todo:
            coin = todo.pop()
            if coin == goal:
                return round(worth[coin], 5)
            for other, value in near[coin].items():
                if other not in worth:
                    worth[other] = worth[coin] * value
                    todo.append(other)
        return -1.0

    return [ask(a, b) for a, b in questions]
