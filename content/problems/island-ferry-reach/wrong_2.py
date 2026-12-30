def island_ferry_reach(n, ferries, start, goal):
    return start == goal or [start, goal] in ferries or [goal, start] in ferries
