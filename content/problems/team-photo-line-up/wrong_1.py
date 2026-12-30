def team_photo_line_up(names, heights):
    people = sorted(zip(heights, names))
    return [name for _, name in people]
