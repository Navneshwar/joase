def two_teams(rivals):
    team = {}
    for first in range(min(1, len(rivals))):
        if first in team:
            continue
        # A new group of people: its first member can go anywhere.
        team[first] = 0
        todo = [first]
        while todo:
            person = todo.pop()
            for other in rivals[person]:
                if other not in team:
                    team[other] = 1 - team[person]
                    todo.append(other)
                elif team[other] == team[person]:
                    return False
    return True
