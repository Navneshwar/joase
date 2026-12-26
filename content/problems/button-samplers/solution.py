def button_samplers(buttons):
    stock = sorted(Counter(buttons).items())
    samplers = []
    path = []
    def choose(i):
        if i == len(stock):
            samplers.append(path[:])
            return
        color,count = stock[i]
        choose(i+1)
        for _ in range(count):
            path.append(color)
            choose(i+1)
        del path[-count:]
    choose(0)
    return samplers
