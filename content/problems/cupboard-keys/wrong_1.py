def cupboard_keys(keys):
    opened = {0}
    queue = deque([0])
    while queue:
        for door in keys[queue.popleft()]:
            if door not in opened:
                opened.add(door)
                queue.append(door)
    return all(i in opened or any(i in row for row in keys) for i in range(len(keys)))
