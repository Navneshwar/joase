def village_notice_board(steps):
    notes = defaultdict(list)
    follows = defaultdict(set)
    seen = []
    for time, (action, person, *rest) in enumerate(steps):
        if action == "post":
            notes[person].append((time, rest[0]))
        elif action == "follow":
            follows[person].add(rest[0])
        elif action == "unfollow":
            follows[person].discard(rest[0])
        else:
            # Each person's notes are in order, so only the last one can be next.
            heap = []
            for other in follows[person] | {person}:
                if notes[other]:
                    last = len(notes[other]) - 1
                    when, note = notes[other][last]
                    heappush(heap, (-when, note, other, last))
            page = []
            while heap and len(page) <= 10:
                _, note, other, i = heappop(heap)
                page.append(note)
                if i > 0:
                    when, earlier = notes[other][i - 1]
                    heappush(heap, (-when, earlier, other, i - 1))
            seen.append(page)
    return seen
