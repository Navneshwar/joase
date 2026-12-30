def shuffled_recipe_steps(mixed):
    return " ".join(part[:-1] for part in sorted(mixed.split()))
