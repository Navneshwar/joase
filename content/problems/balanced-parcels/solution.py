def balanced_parcels(weights):
    total = sum(weights)
    if total % 2:
        return False
    possible = 1
    for weight in weights:
        # Shift a snapshot so each parcel is used only once.
        possible |= possible << weight
    return bool(possible & (1 << (total // 2)))
