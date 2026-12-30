def lonely_balloon(balloons):
    count = Counter(balloons)
    # Going through the list again keeps the order of the balloons.
    for colour in balloons:
        if count[colour] % 2 == 1:
            return colour
    return "All are even"
