def matching_gloves(gloves):
    return all(count == 2 for count in Counter(gloves).values())
