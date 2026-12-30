def words_said_once(a, b):
    return sorted(set(a.split()) ^ set(b.split()))
