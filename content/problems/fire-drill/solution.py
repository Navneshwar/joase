def fire_drill(plan, start):
    height, width = len(plan), len(plan[0])
    seen = {tuple(start)}
    queue = deque([(start[0], start[1], 0)])
    while queue:
        y, x, steps = queue.popleft()
        if steps and (y in (0, height - 1) or x in (0, width - 1)):
            return steps
        for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= a < height and 0 <= b < width and plan[a][b] == "." and (a, b) not in seen:
                # Mark it now, or it joins the queue several times.
                seen.add((a, b))
                queue.append((a, b, steps + 1))
    return -1
