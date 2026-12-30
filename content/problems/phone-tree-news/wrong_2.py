def phone_tree_news(n, head, caller, minutes):
    calls = defaultdict(list)
    for member, boss in enumerate(caller):
        calls[boss].append(member)
    longest = 0
    stack = [(head, 0)]
    while stack:
        member, time = stack.pop()
        longest = max(longest, time)
        for other in calls[member]:
            stack.append((other, time + minutes[member]))
    return sum(minutes)
