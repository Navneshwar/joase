def chess_club_losses(matches):
    losses = Counter()
    for winner, loser in matches:
        # Adding 0 makes sure that the winner is known too.
        losses[winner] += 0
        losses[loser] += 1
    never = sorted(player for player, n in losses.items() if n == 0)
    once = sorted(player for player, n in losses.items() if n == 1)
    return [once, never]
