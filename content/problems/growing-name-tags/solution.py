def growing_name_tags(tags):
    best = {}
    for word in sorted(tags,key=len):
        best[word] = 1 + max(best.get(word[:i]+word[i+1:],0) for i in range(len(word)))
    return max(best.values(),default=0)
