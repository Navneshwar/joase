def ribbon_run(lengths, wanted):
    if wanted not in lengths:
        return [-1, -1]
    first = lengths.index(wanted)
    return [first, first + lengths.count(wanted)]
