def spare_lids(log):
    opened = []
    closed = []
    for event in log:
        if event == "*":
            # A spare lid without a tin writes no label.
            if opened:
                closed.append(opened.pop())
        else:
            opened.append(event)
    # Closed labels are already in time order.
    return "".join(closed)
