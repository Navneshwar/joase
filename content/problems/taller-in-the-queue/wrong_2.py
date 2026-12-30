def taller_in_the_queue(head):
    answer = []
    # The stack holds the places and heights that still wait for a taller person.
    waiting = []
    place = 0
    while head:
        answer.append(0)
        while waiting and waiting[-1][1] <= head.val:
            answer[waiting.pop()[0]] = head.val
        waiting.append((place, head.val))
        place += 1
        head = head.next
    return answer
