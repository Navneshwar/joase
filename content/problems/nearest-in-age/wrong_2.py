def nearest_in_age(ages):
    ages = sorted(ages)
    return sum(b - a for a, b in zip(ages, ages[1:]))
