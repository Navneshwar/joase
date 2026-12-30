def decision_tree_vote(root):
    if not root.left:
        return root.val == 1
    left, right = decision_tree_vote(root.left), decision_tree_vote(root.right)
    return left and right if root.val == 2 else left or right
