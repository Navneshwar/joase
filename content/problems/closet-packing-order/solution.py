def closet_packing_order(root):
    packed = []
    def pack(node):
        if node:
            pack(node.left)
            pack(node.right)
            packed.append(node.val)
    pack(root)
    return packed
