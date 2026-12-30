def chatting_campers(camp):
    rows = [sum(row) for row in camp]
    columns = [sum(column) for column in zip(*camp)]
    chatting = 0
    for i, row in enumerate(camp):
        for j, tent in enumerate(row):
            # Each count includes the tent itself.
            if tent and (rows[i] > 1 and columns[j] > 1):
                chatting += 1
    return chatting
