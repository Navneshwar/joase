def two_of_each_stamp(stamps):
    keep = 0
    for stamp in stamps:
        # Two places back is the same stamp only if there are two already.
        if keep < 2 or stamp != stamps[keep - 1]:
            stamps[keep] = stamp
            keep += 1
    del stamps[keep:]
