def team_photo_line_up(names, heights):
    people = sorted(zip(names, heights), reverse=True)
    return [name for _, name in people]
