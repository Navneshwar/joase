def hungry_cats(cats, fish):
    cats = sorted(cats)
    happy = 0
    for size in sorted(fish):
        # Give the smallest fish that works to the most modest cat.
        if happy < len(cats) and size >= cats[happy]:
            happy += 1
    return happy
