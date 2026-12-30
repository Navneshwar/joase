def clear_winner_votes(votes):
    winner = votes.index(max(votes))
    # Compare with everybody except the winner.
    if all(votes[winner] >= 2 * vote for i, vote in enumerate(votes) if i != winner):
        return votes[winner]
    return -1
