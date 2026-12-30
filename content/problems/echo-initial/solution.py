def echo_initial(log):
    seen = set()
    for initial in log:
        if initial in seen:
            return initial
        seen.add(initial)
