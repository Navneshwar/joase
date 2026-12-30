def closet_packing_order(root):
    packed = []
    def pack(node):
        if node:
            pack(node.right)
            pack(node.left)
            packed.append(node.val)
    pack(root)
    return packed
