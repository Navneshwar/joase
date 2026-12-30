def star_at_the_party(knows):
    n = len(knows)
    star = 0
    for person in range(1, n):
        # If the candidate knows somebody, only that person can still be the star.
        if knows[star][person]:
            star = person
    for person in range(n):
        if person != star and (knows[star][person] or not knows[person][star]):
            return -1
    return star
