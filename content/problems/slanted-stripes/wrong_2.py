def slanted_stripes(cloth):
    return all(cloth[i][i] == cloth[0][0] for i in range(min(len(cloth), len(cloth[0]))))
