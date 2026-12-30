def kiln_batches(batches):
    steps = 0
    while any(a < b for a, b in zip(batches, batches[1:])):
        best = 0
        for i in range(1, len(batches) - 1):
            if batches[i] + batches[i + 1] < batches[best] + batches[best + 1]:
                best = i
        batches[best:best + 2] = [batches[best] + batches[best + 1]]
        steps += 1
    return steps
