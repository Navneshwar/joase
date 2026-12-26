def archive_dials(blocked, goal):
    def turns(code):
        for i,digit in enumerate(code):
            for step in (-1, 1):
                yield code[:i] + str((int(digit) + step) % 10) + code[i+1:]
    seen = set(blocked)
    if '0000' in seen:
        return -1
    queue = deque([('0000', 0)])
    seen.add('0000')
    while queue:
        code, distance = queue.popleft()
        if code == goal:
            return distance
        for other in turns(code):
            if other not in seen:
                seen.add(other)
                queue.append((other,distance+1))
    return -1
