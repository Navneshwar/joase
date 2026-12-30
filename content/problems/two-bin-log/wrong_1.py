def two_bin_log(log):
    seen_b = False
    for parcel in log:
        if parcel == 'b':
            seen_b = True
        elif seen_b:
            return False
    return seen_b
