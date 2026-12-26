def letter_trails(board, words):
    trie = {}
    for word in words:
        branch = trie
        for ch in word:
            branch = branch.setdefault(ch,{})
        branch['!'] = word
    result = []
    used = set()
    def visit(i,j,parent):
        ch = board[i][j]
        branch = parent.get(ch)
        if branch is None or (i,j) in used:
            return
        if '!' in branch:
            result.append(branch.pop('!'))
        used.add((i,j))
        for a,b in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
            if branch and 0 <= a < len(board) and 0 <= b < len(board[0]):
                visit(a,b,branch)
        used.remove((i,j))
        # A spent prefix cannot produce another requested word.
        if not branch:
            del parent[ch]
    for i,row in enumerate(board):
        for j in range(len(row)):
            visit(i,j,trie)
    return result
