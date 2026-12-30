def weakest_link_teams(strengths):
    # Neighbours in sorted order lose the least.
    return sum(sorted(strengths)[:len(strengths) // 2])
