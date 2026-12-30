def odd_points_race(ann, ben):
    sum_ann = sum_ben = 0
    leader = []
    for a, b in zip(ann, ben):
        if a % 2:
            sum_ann += a
        if b % 2:
            sum_ben += b
        leader.append(max(sum_ann, sum_ben))
    return leader
