def same_tune(tunes):
    groups = {}
    for tune in tunes:
        # The steps between letters do not change when a tune is shifted.
        key = tuple((ord(b) - ord(a)) % 26 for a, b in zip(tune, tune[1:]))
        groups.setdefault((len(tune), key), []).append(tune)
    return list(groups.values())
