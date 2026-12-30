def lonely_balloon(balloons):
    count = Counter(balloons)
    return min((c for c in count if count[c] % 2), default="All are even")
