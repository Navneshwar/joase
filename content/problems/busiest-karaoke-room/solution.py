def busiest_karaoke_room(n, bookings):
    free = list(range(n))
    busy = []
    used = [0] * n
    for start, end in sorted(bookings):
        while busy and busy[0][0] <= start:
            heappush(free, heappop(busy)[1])
        if free:
            room = heappop(free)
        else:
            # Wait for the first room. The stay moves back by the same time.
            ready, room = heappop(busy)
            end += ready - start
        heappush(busy, (end, room))
        used[room] += 1
    return used.index(max(used))
