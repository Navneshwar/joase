def train_car_plates(plate, k):
    signs = plate.replace("-", "").upper()
    # The rest of the division is the short first group.
    first = 0
    groups = [signs[:first]] if first else []
    groups += [signs[i:i + k] for i in range(first, len(signs), k)]
    return "-".join(groups)
