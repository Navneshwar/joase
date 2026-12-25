def weigh_slips(slips):
    values = []
    for slip in slips:
        if slip in ("sum", "gap"):
            newer = values.pop(0)
            older = values.pop()
            result = older + newer if slip == "sum" else older - newer
            values.append(result)
        else:
            values.append(int(slip))
    return values.pop()
