def words_said_once(a, b):
    # Once in total is the same as once in both sentences together.
    count = Counter(a.split() + b.split())
    return [word for word, times in count.items() if times == 1]
