def foldable_inscription(letters):
    length = [0] * len(letters)
    for left in range(len(letters)-1, -1, -1):
        diagonal = 0
        length[left] = 1
        for right in range(left+1, len(letters)):
            old = length[right]
            if letters[left] == letters[right]:
                length[right] = 2 + diagonal
            else:
                length[right] = max(length[right], length[right-1])
            diagonal = old
    return length[-1] if length else 0
