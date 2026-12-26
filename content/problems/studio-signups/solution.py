def studio_signups(slips):
    n = len(slips)
    parent = list(range(n))
    def root(x):
        while x != parent[x]:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    owner = {}
    for i,slip in enumerate(slips):
        for tag in slip[1:]:
            if tag in owner:
                parent[root(i)] = root(owner[tag])
            owner[tag] = i
    groups = defaultdict(list)
    for tag,i in owner.items():
        groups[root(i)].append(tag)
    return [[slips[i][0]] + sorted(tags) for i,tags in groups.items()]
