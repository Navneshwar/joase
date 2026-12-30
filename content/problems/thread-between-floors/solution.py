def thread_between_floors(floors):
    threads = above = 0
    for floor in floors:
        hooks = floor.count("1")
        # An empty floor changes nothing.
        if hooks:
            threads += above * hooks
            above = hooks
    return threads
