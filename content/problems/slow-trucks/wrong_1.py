def slow_trucks(goal, places, speeds):
    groups = 0
    slowest = 0
    # Start with the truck nearest to the goal.
    for place, speed in sorted(zip(places, speeds), reverse=True):
        hours = (goal - place) / speed
        if hours >= slowest:
            # It never catches the group in front.
            groups += 1
            slowest = hours
    return groups
