def four_course_menu(dishes, target):
    dishes = sorted(dishes)
    size = len(dishes)
    menus = []
    for a in range(size - 3):
        if a > 0 and dishes[a] == dishes[a - 1]:
            continue
        for b in range(a + 1, size - 2):
            if b > a + 1 and dishes[b] == dishes[b - 1]:
                continue
            left, right = b + 1, size - 1
            while left < right:
                total = dishes[a] + dishes[b] + dishes[left] + dishes[right]
                if total < target:
                    left += 1
                elif total > target:
                    right -= 1
                else:
                    menus.append([dishes[a], dishes[b], dishes[left], dishes[right]])
                    left += 1
                    # Skip equal dishes, or the same menu comes again.
                    while left < right and dishes[left] == dishes[left - 1]:
                        left += 1
    return menus
