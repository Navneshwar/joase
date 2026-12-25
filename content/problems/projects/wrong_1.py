def projects(projects):
    jobs = sorted(projects, key=lambda job: job[1])
    ends = [job[1] for job in jobs]
    best = [0]
    for index, (start, end, reward) in enumerate(jobs):
        # How many jobs end before this one starts.
        before = bisect_right(ends, start)
        best.append(max(best[index], best[before] + reward))
    return best[-1]
