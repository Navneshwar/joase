def gallery_walks(doors):
    queue = deque([[0]])
    walks = []
    while queue:
        path = queue.popleft()
        if path[-1] == len(doors)-1:
            walks.append(path)
        else:
            for room in doors[path[-1]][:1]:
                queue.append(path + [room])
    return walks
