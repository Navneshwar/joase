def popular_colours_ribbon(ribbon, k):
    count = Counter(ribbon)
    return sum(n for n in count.values() if n >= k)
