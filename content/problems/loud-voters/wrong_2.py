def loud_voters(votes):
    return [max(set(votes), key=votes.count)]
