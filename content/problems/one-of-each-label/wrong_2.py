def one_of_each_label(labels):
    keep = 0
    for label in labels:
        # Write a label only when it differs from the last one kept.
        if keep == 0 or label != labels[keep - 1]:
            labels[keep] = label
            keep += 1
    del labels[keep + 1:]
