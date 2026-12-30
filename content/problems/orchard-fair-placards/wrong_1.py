def orchard_fair_placards(scores):
    medals = ["Gold Medal", "Silver Medal", "Bronze Medal"]
    labels = {}
    for place, score in enumerate(sorted(scores, reverse=False), 1):
        labels[score] = medals[place - 1] if place <= 3 else str(place)
    return [labels[score] for score in scores]
