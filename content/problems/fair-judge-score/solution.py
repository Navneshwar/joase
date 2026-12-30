def fair_judge_score(points):
    total = sum(points) - min(points) - max(points)
    return round(total / (len(points) - 2), 5)
