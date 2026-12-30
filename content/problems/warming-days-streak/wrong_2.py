def warming_days_streak(temperatures):
    longest = streak = 1
    for before, today in zip(temperatures, temperatures[1:]):
        streak = streak + 1 if today > before else streak
        longest = max(longest, streak)
    return longest
