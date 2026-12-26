def one_doctor(visits):
    visits = sorted(visits)
    # After sorting, only neighbours can be the first to overlap.
    for i in range(1, len(visits)):
        if visits[i][0] <= visits[i - 1][1]:
            return False
    return True
