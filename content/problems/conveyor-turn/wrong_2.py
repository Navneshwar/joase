def conveyor_turn(boxes, k):
    k %= len(boxes)
    boxes = boxes[-k:] + boxes[:-k]
