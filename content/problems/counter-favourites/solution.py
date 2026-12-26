def counter_favourites(orders, count):
    sales = Counter(orders)
    return heapq.nsmallest(count,sales,key=lambda name:(-sales[name], name))
