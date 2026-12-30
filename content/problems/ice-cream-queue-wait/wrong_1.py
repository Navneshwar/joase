def ice_cream_queue_wait(wants, k):
    minutes = 0
    for i, want in enumerate(wants):
        # People behind k do not buy any more after the last round of k.
        rounds = wants[k]
        minutes += min(want, rounds)
    return minutes
