def one_cook_many_dishes(n, logs):
    minutes = [0] * n
    open_dishes = []
    before = 0
    for log in logs:
        dish, what, time = log.split(":")
        dish, time = int(dish), int(time)
        if what == "start":
            if open_dishes:
                minutes[open_dishes[-1]] += time - before
            open_dishes.append(dish)
            before = time
        else:
            # The end minute belongs to the dish, so add 1.
            minutes[open_dishes.pop()] += time - before + 1
            before = time + 1
    return minutes
