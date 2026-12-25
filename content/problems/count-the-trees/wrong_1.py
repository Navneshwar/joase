def count_the_trees(n):
    trees = [1] + [0] * n
    for size in range(1, n + 1):
        for left in range(size):
            # left values below the root, the others above it.
            trees[size] += trees[left] + trees[size - 1 - left]
    return trees[n]
