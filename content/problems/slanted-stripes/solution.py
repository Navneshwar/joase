def slanted_stripes(cloth):
    for i in range(1, len(cloth)):
        for j in range(1, len(cloth[0])):
            # It is enough to compare with the next field up and to the left.
            if cloth[i][j] != cloth[i - 1][j - 1]:
                return False
    return True
