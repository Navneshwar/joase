def decision_tree_vote(root):
    if not root.left:
        return True
    left, right = decision_tree_vote(root.left), decision_tree_vote(root.right)
    return left or right if root.val == 2 else left and right
