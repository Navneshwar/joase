def conveyor_turn(boxes, k):
    k = min(k, len(boxes))

    def flip(left, right):
        while left < right:
            boxes[left], boxes[right] = boxes[right], boxes[left]
            left += 1
            right -= 1

    # Flip everything, then put both parts back the right way round.
    flip(0, len(boxes) - 1)
    flip(0, k - 1)
    flip(k, len(boxes) - 1)
