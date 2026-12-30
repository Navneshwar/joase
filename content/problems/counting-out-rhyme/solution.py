def counting_out_rhyme(n, k):
    # In a circle of 1 the winner stands at place 0.
    winner = 0
    for size in range(2, n + 1):
        winner = (winner + k) % size
    return winner + 1
