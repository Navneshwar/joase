def helpers_and_jobs(difficulty, profit, workers):
    jobs = sorted(zip(difficulty, profit))
    total = best = i = 0
    for skill in sorted(workers):
        # Every job that was possible stays possible for a better worker.
        while i < len(jobs) and jobs[i][0] <= skill:
            best = max(best, jobs[i][1])
            i += 1
        total += best
    return total
