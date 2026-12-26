def exactly_k_flavours(sweets, k):
    def at_most(limit):
        count = Counter()
        start = runs = 0
        for end, flavour in enumerate(sweets):
            count[flavour] += 1
            while len(count) > limit:
                count[sweets[start]] -= 1
                if count[sweets[start]] == 0:
                    del count[sweets[start]]
                start += 1
            runs += end - start + 1
        return runs

    # Runs with at most k flavours, without those with fewer.
    return at_most(k) - at_most(k - 1)
