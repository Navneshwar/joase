def copy_the_club_map(friends, start):
    # number links each old member to its copy, so nobody is copied twice.
    number = {start: 0}
    queue = deque([start])
    copy = []
    while queue:
        member = queue.popleft()
        for friend in friends[member]:
            if friend not in number:
                number[friend] = len(number)
                queue.append(friend)
        copy.append([number[friend] for friend in friends[member]])
    return copy
