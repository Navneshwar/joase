def bike_lock_wheels(n):
    goal = str(n).zfill(5)
    wheels = ["0"] * 5
    shown = ["00000"]
    for i in range(4, -1, -1):
        while wheels[i] != goal[i]:
            wheels[i] = str(int(wheels[i]) + 1)
            shown.append("".join(wheels))
    return shown
