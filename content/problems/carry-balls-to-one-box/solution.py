def carry_balls_to_one_box(boxes):
    steps = [0] * len(boxes)
    for order in (range(len(boxes)), range(len(boxes) - 1, -1, -1)):
        balls = moves = 0
        for i in order:
            # All balls so far had to come one box further.
            steps[i] += moves
            balls += boxes[i] == "1"
            moves += balls
    return steps
