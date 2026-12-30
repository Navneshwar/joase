def echo_initial(log):
    for initial in log:
        if log.count(initial) >= 2:
            return initial
