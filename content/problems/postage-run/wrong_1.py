def postage_run(stamps):
    missing = 1
    for value in sorted(stamps):
        if value >= missing:
            break
        # Add this stamp to every total from zero through missing - 1.
        missing += value
    return missing
