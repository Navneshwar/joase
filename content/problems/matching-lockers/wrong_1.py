def matching_lockers(codes, k):
    pairs = 0
    for j in range(len(codes)):
        for i in range(j):
            if codes[i] == codes[j] and (i + 1) * (j + 1) % k == 0:
                pairs += 1
    return pairs
