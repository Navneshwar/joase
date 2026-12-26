def silent_referee(n, votes):
    score = [0]*(n+1)
    for a,b in votes:
        score[a] -= 0
        score[b] += 1
    for person in range(1,n+1):
        if score[person] == n-1:
            return person
    return -1
