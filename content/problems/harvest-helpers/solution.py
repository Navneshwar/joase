def harvest_helpers(wages, count, view):
    front, back = [], []
    left, right = 0, len(wages) - 1
    total = 0
    for _ in range(count):
        # Fill both groups. A person between them can join only one.
        while len(front) < view and left <= right:
            heappush(front, (wages[left], left))
            left += 1
        while len(back) < view and left <= right:
            heappush(back, (wages[right], right))
            right -= 1
        if not back or (front and front[0] <= back[0]):
            total += heappop(front)[0]
        else:
            total += heappop(back)[0]
    return total
