def one_of_each_label(labels):
    for i, label in enumerate(labels):
        if i and labels[i - 1] == label:
            labels.pop(i)
