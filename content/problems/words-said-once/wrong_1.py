def words_said_once(a, b):
    return list(set(a.split()) ^ set(b.split()))
