def shuffled_recipe_steps(mixed):
    parts = mixed.split()
    right = [""] * len(parts)
    for part in parts:
        # The last character is the place, counted from 1.
        right[int(part[-1]) - 1] = part[:-1]
    return " ".join(right)
