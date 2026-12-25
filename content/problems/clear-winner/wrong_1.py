def clear_winner(votes):
    winner, lead = None, 0
    for vote in votes:
        if winner is None:
            winner = vote
        # Every other vote cancels one vote for the leader.
        lead += 1 if vote == winner else -1
    return winner
