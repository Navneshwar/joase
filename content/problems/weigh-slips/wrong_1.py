def weigh_slips(slips):
    values = []
    for slip in slips:
        if slip in ("sum", "gap"):
            newer = values.pop()
            older = values.pop()
            result = older + newer if slip == "sum" else newer - older
            values.append(result)
        else:
            values.append(int(slip))
    return values.pop()
