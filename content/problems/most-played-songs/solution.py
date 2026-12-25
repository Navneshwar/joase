def most_played_songs(played, k):
    count = Counter(played)
    heap = [(-times, song) for song, times in count.items()]
    heapify(heap)
    return [heappop(heap)[1] for _ in range(k)]
