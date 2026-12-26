def tidy_spice_rack(rack, jar):
    for row in rack:
        if row[0] <= jar <= row[-1]:
            return jar in row
    return False
