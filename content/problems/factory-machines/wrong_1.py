def factory_machines(machines, t):
    low, high = 1, min(machines) * t
    while low < high:
        time = (low + high) // 2
        if sum(time // machine for machine in machines) >= t:
            high = time - 1
        else:
            low = time + 1
    return low
