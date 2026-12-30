def frog_find_zero(power, start):
    seen = {start}
    queue = deque([start])
    while queue:
        i = queue.popleft()
        if power[i] == 0:
            return True
        for j in (i - power[i], i + power[i]):
            # Without the set, the frog could jump in circles for ever.
            if 0 <= j < len(power) and j not in seen:
                seen.add(j)
                queue.append(j)
    return False
