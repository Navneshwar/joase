def lonely_houses_far(houses, shops, d):
    return sum(any(abs(house - shop) > d for shop in shops) for house in houses)
