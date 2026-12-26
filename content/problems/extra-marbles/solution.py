def extra_marbles(marbles, extra):
    most = max(marbles)
    # Giving marbles to a child does not change what the others have.
    return [count + extra >= most for count in marbles]
