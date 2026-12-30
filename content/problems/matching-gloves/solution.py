def matching_gloves(gloves):
    return all(count % 2 == 0 for count in Counter(gloves).values())
