def patient_tree_reader(root, steps):
    waiting = []

    def go_left(node):
        # Everyone on the way down to the left waits for their turn.
        while node:
            waiting.append(node)
            node = node.left

    go_left(root)
    answers = []
    for step in steps:
        if step == "more":
            answers.append(bool(waiting))
        else:
            node = waiting.pop()
            answers.append(node.val)
            go_left(node.right)
    return answers
