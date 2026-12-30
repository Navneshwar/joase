def weakest_link_teams(strengths):
    # Neighbours in sorted order lose the least.
    return sum(sorted(strengths)[1::2])
