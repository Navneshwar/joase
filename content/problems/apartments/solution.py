def apartments(desired, sizes, k):
    desired, sizes = sorted(desired), sorted(sizes)
    person = flat = homes = 0
    while person < len(desired) and flat < len(sizes):
        if sizes[flat] < desired[person] - k:
            flat += 1
        elif sizes[flat] > desired[person] + k:
            person += 1
        else:
            homes += 1
            person += 1
            flat += 1
    return homes
