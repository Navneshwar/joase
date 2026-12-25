def weigh_slips(slips):
    values = []
    for slip in slips:
        if slip in ("sum", "gap"):
            # The first value off the pile is the newer one.
            newer = values.pop()
            older = values.pop()
            result = older + newer if slip == "sum" else older - newer
            values.append(result)
        else:
            # Printed numbers arrive as text.
            values.append(int(slip))
    return values.pop()
