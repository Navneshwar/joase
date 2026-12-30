def shared_type_tray(labels):
    shared = collections.Counter(labels[0])
    for label in labels[1:]:
        shared &= collections.Counter(label)
    return list(shared.elements())
