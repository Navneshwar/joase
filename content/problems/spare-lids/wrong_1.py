def spare_lids(log):
    opened = []
    closed = []
    for event in log:
        if event == "*":
            if opened:
                closed.append(opened.pop(0))
        else:
            opened.append(event)
    return "".join(closed)
