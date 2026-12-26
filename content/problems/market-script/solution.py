def market_script(words):
    letters = set(''.join(words))
    after = {ch:set() for ch in letters}
    degree = dict.fromkeys(letters,0)
    for first,second in zip(words,words[1:]):
        for a,b in zip(first,second):
            if a != b:
                if b not in after[a]:
                    after[a].add(b)
                    degree[b] += 1
                break
        else:
            if len(first) > len(second):
                return ''
    ready = sorted(ch for ch in letters if not degree[ch])
    order = []
    while ready:
        a = heappop(ready)
        order.append(a)
        for b in after[a]:
            degree[b] -= 1
            if not degree[b]:
                heappush(ready,b)
    return ''.join(order) if len(order) == len(letters) else ''
