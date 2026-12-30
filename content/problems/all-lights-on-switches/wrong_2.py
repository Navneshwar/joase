def all_lights_on_switches(switches):
    goal = 0
    for switch in switches:
        goal = max(goal, switch)
    def count(i, lamps):
        if i == len(switches):
            return int(lamps == goal)
        # Skip this switch, or use it.
        return count(i + 1, lamps) + count(i + 1, lamps | switches[i])
    return count(0, 0)
