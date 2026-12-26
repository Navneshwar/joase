def search_box_tips(goods, typed):
    goods = sorted(goods)
    tips = []
    start = 0
    for i in range(1, len(typed) + 1):
        prefix = typed[:i]
        # Names with this beginning stand together in the sorted list.
        start = bisect_left(goods, prefix, start)
        tips.append([name for name in goods[start:start + 3] if name.startswith(prefix)])
    return tips
