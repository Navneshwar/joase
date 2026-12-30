def rare_stamps_first(stamps):
    count = Counter(stamps)
    # The minus sign puts the larger number first in a tie.
    return sorted(stamps, key=lambda kind: (count[kind], -kind))
