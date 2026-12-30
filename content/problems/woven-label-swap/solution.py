def woven_label_swap(first, second):
    differences = []
    for a, b in zip(first, second):
        if a != b:
            differences.append((a, b))
            if len(differences) > 2:
                return False
    if not differences:
        return True
    return len(differences) == 2 and differences[0] == differences[1][::-1]
