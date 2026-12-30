def kth_single_sock(socks, k):
    count = Counter(socks)
    for sock in socks:
        if count[sock] == 1:
            k -= 1
            if k == 0:
                return sock
    return ""
