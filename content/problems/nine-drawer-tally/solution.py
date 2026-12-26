def nine_drawer_tally(k, total):
    answers = []
    path = []
    def choose(first,remaining):
        if len(path) == k:
            if remaining == 0:
                answers.append(path[:])
            return
        for drawer in range(first, min(9,remaining)+1):
            path.append(drawer)
            choose(drawer+1,remaining-drawer)
            path.pop()
    choose(1,total)
    return answers
