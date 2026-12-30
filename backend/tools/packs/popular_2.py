"""Well-known LeetCode questions, second part. See popular_1.py for how these packs work."""
import random
from placement_1 import bst, ints, word
from popular_1 import N1, T, grid, pack, tree, words
r = random.randint
P, E = pack()

E("pascals-triangle-ii", "pyramid-of-cups-row", "One Row of the Number Pyramid", "dynamic-programming", "linear-dp",
  "In a number pyramid, row 0 is `[1]`. Every row is one longer than the row above. It starts and ends with 1, and every number in between is the sum of the two numbers above it. Return row `n`.",
  '''
def f(n):
    row = [1]
    for _ in range(n):
        # Each pair of neighbours gives one number of the next row.
        row = [1] + [a + b for a, b in zip(row, row[1:])] + [1]
    return row''', '''
def f(n):
    row = [1]
    for k in range(1, n + 1):
        row.append(row[-1] * (n - k + 1) // k)
    return row''',
  [(("range(n)", "range(n - 1)"), "off_by_one"), (("a + b for", "a * b for"), "misread")],
  ["What do you need to build a row?", "Only the row above it.", "Start with [1]. For each new row, add up all pairs of neighbours and put a 1 at both ends. After n steps you have row n."],
  [[5], [1]], ["Row 4 is 1 4 6 4 1, and its pairs give 5 10 10 5.", "Only the two ends."],
  lambda: [[n] for n in (0, 2, 3, 4, 6, 7, 10, 15, 21, 33)], ["0 <= n <= 33"], "O(n * n)", "O(n)")

def swapped(n):
    t = bst(random.sample(range(1, 9 * n), n))
    a, b = random.sample([i for i, v in enumerate(t) if v is not None], 2)
    t[a], t[b] = t[b], t[a]
    return [t]

E("recover-binary-search-tree", "two-mixed-up-labels", "Two Labels Got Mixed Up", "trees", "search-tree-order",
  "In a binary search tree with different numbers, exactly two nodes had their numbers swapped by mistake. Repair the tree: swap these two numbers back, without changing the shape. Return the root.",
  '''
def f(root):
    first = second = before = None
    def visit(node):
        nonlocal first, second, before
        if node:
            visit(node.left)
            if before and before.val > node.val:
                # The first fall shows the large number, the last fall the small one.
                first = first or before
                second = node
            before = node
            visit(node.right)
    visit(root)
    first.val, second.val = second.val, first.val
    return root''', '''
def f(root):
    nodes = []
    def visit(node):
        if node:
            visit(node.left)
            nodes.append(node)
            visit(node.right)
    visit(root)
    for node, value in zip(nodes, sorted(n.val for n in nodes)):
        node.val = value
    return root''',
  [(("first = first or before", "first = before"), "pointer_not_moved"), (("                second = node", "                second = second or node"), "misread")],
  ["If you read the tree in sorted order, what looks wrong?", "At one or two places the numbers fall instead of rise.", "Walk left side, node, right side, and remember the node before. At the first fall, the node before is wrong. At the last fall, the current node is wrong. Swap their numbers."],
  [[[5, 8, 3, 1, 4]], [[2, 3, 1]]], ["In order it reads 1, 8, 4, 5, 3. 8 and 3 stand in the wrong places.", "In order it reads 3, 2, 1. 3 and 1 change places."],
  lambda: [[[1, 2]], [[2, None, 1]], [[1, 3, None, None, 2]]] + [swapped(n) for n in (3, 4, 5, 7, 9, 14, 30, 90)],
  ["2 <= number of nodes <= 1000"], "O(n)", "O(height)", kinds=T, nodes_out=True)

E("remove-invalid-parentheses", "fix-the-bracket-note", "Fix the Brackets, All Ways", "backtracking", "constraint-search",
  "`text` holds small letters and the brackets `(` and `)`. Remove as few brackets as possible so that the brackets are correct: each one that opens is closed later, and none closes too early. Return all different texts you can get this way, in any order.",
  '''
def f(text):
    def correct(part):
        depth = 0
        for c in part:
            depth += (c == "(") - (c == ")")
            if depth < 0:
                return False
        return depth == 0
    level = {text}
    while True:
        good = [part for part in sorted(level) if correct(part)]
        # The first level with a correct text has the fewest removals.
        if good:
            return good
        level = {part[:i] + part[i + 1:] for part in level for i in range(len(part)) if part[i] in "()"}''', '''
def f(text):
    best, found = -1, set()
    def go(i, depth, kept):
        nonlocal best, found
        if depth < 0:
            return
        if i == len(text):
            if depth == 0:
                if len(kept) > best:
                    best, found = len(kept), set()
                if len(kept) == best:
                    found.add(kept)
            return
        if text[i] in "()":
            go(i + 1, depth, kept)
        go(i + 1, depth + (text[i] == "(") - (text[i] == ")"), kept + text[i])
    go(0, 0, "")
    return list(found)''',
  [(("            if depth < 0:\n                return False\n", ""), "misread"), (("return good", "return good[:1]"), "wrong_return")],
  ["How do you make sure that you remove as few brackets as possible?", "Try all texts with one removal, then all with two, and so on.", "Keep a set of texts, so that no text appears twice. If some of them are correct, these are the answer. Otherwise remove one bracket from each text in every possible way and look again."],
  [["(a))b)"], ["((x"]], ["Two of the three closing brackets have to go.", "Without brackets, only x is left."],
  lambda: [["a"], [""], [")("], ["()"], ["())()"], ["(()("], [")a("], ["((a)b))"]] + [[word(n, "()a")] for n in (6, 8, 9, 10, 11)],
  ["0 <= len(text) <= 20", "At most 12 brackets"], "O(2 to the power of n * n)", "O(2 to the power of n)", compare="return_unordered")

E("toeplitz-matrix", "slanted-stripes", "The Cloth with Slanted Stripes", "arrays", "matrix-walk",
  "A cloth is a grid of colour numbers. It is woven right if every diagonal that runs from the top left to the bottom right has only one colour. Return True if the cloth is right, otherwise False.",
  '''
def f(cloth):
    for i in range(1, len(cloth)):
        for j in range(1, len(cloth[0])):
            # It is enough to compare with the next field up and to the left.
            if cloth[i][j] != cloth[i - 1][j - 1]:
                return False
    return True''', '''
def f(cloth):
    colours = defaultdict(set)
    for i, row in enumerate(cloth):
        for j, colour in enumerate(row):
            colours[i - j].add(colour)
    return all(len(s) == 1 for s in colours.values())''',
  [(("cloth[i - 1][j - 1]", "cloth[i - 1][j]"), "misread"), '''
def f(cloth):
    return all(cloth[i][i] == cloth[0][0] for i in range(min(len(cloth), len(cloth[0]))))'''],
  ["Do you have to follow a whole diagonal?", "No. Compare each field with its neighbour up and to the left.", "Go through all fields without the first row and the first column. If one differs from the field one row up and one column to the left, the answer is False."],
  [[[[5, 8, 2], [7, 5, 8]]], [[[1, 2], [3, 4]]]], ["The diagonals are 7, then 5 5, then 8 8, then 2.", "1 and 4 differ."],
  lambda: [[[[1]]], [[[1, 2, 3]]], [[[1], [2]]], [[[1, 2], [2, 2]]], [[[1, 2], [2, 1]]], [[[1, 1], [1, 1], [1, 2]]]] + [[(lambda s: [[s[j - i + n] for j in range(m)] for i in range(n)])(ints(n + m, 0, 9))] for n, m in ((3, 4), (6, 5), (20, 20))] + [[(lambda g: [*g[:-1], g[-1][:-1] + [9]])([[0] * 30 for _ in range(30)])]],
  ["1 <= rows, columns <= 200"], "O(rows * columns)", "O(1)")

E("most-stones-removed-with-same-row-or-column", "clear-the-chess-pawns", "Clear the Stones", "graphs", "union-find",
  "Stones lie on a large board, and `stones` holds their places `[row, column]`, all different. You may take a stone away if another stone that is still there lies in the same row or the same column. Return the largest number of stones that you can take away.",
  '''
def f(stones):
    boss = {}
    def find(x):
        boss.setdefault(x, x)
        while boss[x] != x:
            boss[x] = boss[boss[x]]
            x = boss[x]
        return x
    for row, column in stones:
        # ~column is negative, so it is never the same as a row.
        boss[find(row)] = find(~column)
    # In every connected group exactly one stone stays.
    return len(stones) - len({find(row) for row, _ in stones})''', '''
def f(stones):
    left = set(map(tuple, stones))
    groups = 0
    while left:
        groups += 1
        stack = [left.pop()]
        while stack:
            a, b = stack.pop()
            near = {s for s in left if s[0] == a or s[1] == b}
            left -= near
            stack += near
    return len(stones) - groups''',
  [(("find(~column)", "find(column)"), "misread"), (("len(stones) - len({find(row) for row, _ in stones})", "len({find(row) for row, _ in stones})"), "wrong_return")],
  ["Think of a group of stones connected by rows and columns. How many can go?", "All but one, if you take them away in a good order.", "Join every row with every column that has a stone in common. Each group that comes out keeps one stone. So the answer is the number of stones minus the number of groups."],
  [[[[0, 0], [0, 3], [2, 3], [5, 1]]], [[[1, 1], [2, 2]]]], ["The first three are one group, the last stone is alone.", "They share no row and no column."],
  lambda: [[[[0, 0]]], [[[0, 1], [1, 0]]], [[[0, 1], [1, 2]]], [[[0, 0], [0, 1], [1, 0], [1, 1]]]] + [[[list(t) for t in {(r(0, m), r(0, m)) for _ in range(n)}]] for n, m in ((4, 4), (7, 6), (10, 9), (25, 20), (60, 60))] + [[[list(t) for t in sorted({(r(0, 900), r(0, 900)) for _ in range(1000)})]]],
  ["1 <= len(stones) <= 1000", "0 <= row, column <= 10000"], "O(n)", "O(n)")

E("split-a-string-in-balanced-strings", "left-right-dance", "The Left and Right Dance", "greedy", "sort-then-pick",
  "A dance is a text of `L` and `R` steps, with equally many of both. Cut it into as many parts as possible so that every part has as many `L` as `R`. Return the number of parts.",
  '''
def f(steps):
    parts = balance = 0
    for step in steps:
        balance += 1 if step == "L" else -1
        # Cut as soon as it is possible.
        if balance == 0:
            parts += 1
    return parts''', '''
def f(steps):
    n = len(steps)
    best = [0] + [-inf] * n
    for end in range(1, n + 1):
        for start in range(end):
            part = steps[start:end]
            if part.count("L") == part.count("R"):
                best[end] = max(best[end], best[start] + 1)
    return best[n]''',
  ['''
def f(steps):
    return steps.count("LR") + steps.count("RL")''', (("if balance == 0:", "if balance >= 0:"), "misread")],
  ["When can you cut?", "Whenever both steps appeared equally often so far.", "Count L as +1 and R as -1. Each time the sum is 0, a part can end. Cutting early never hurts, because the rest is balanced again."],
  [["LLRRRL"], ["LLLRRR"]], ["LLRR and RL.", "The sum is 0 only at the end."],
  lambda: [["LR"], ["RL"], ["LRLR"], ["RLLR"], ["LLRLRR"]] + [["".join(random.sample("L" * n + "R" * n, 2 * n))] for n in (3, 4, 6, 9, 15, 45, 500)],
  ["2 <= len(steps) <= 1000"], "O(n)", "O(1)")

E("maximum-binary-tree", "tallest-first-tree", "The Tallest Becomes the Root", "stack", "monotonic-stack",
  "Build a binary tree from a list of different heights. The largest height is the root. Everything before it in the list forms the left side, everything after it the right side, built by the same rule. Return the root.",
  '''
def f(heights):
    stack = []
    for height in heights:
        node = TreeNode(height)
        # All smaller nodes at the end go below the new one, on its left.
        while stack and stack[-1].val < height:
            node.left = stack.pop()
        if stack:
            stack[-1].right = node
        stack.append(node)
    return stack[0]''', '''
def f(heights):
    if not heights:
        return None
    i = heights.index(max(heights))
    return TreeNode(heights[i], f(heights[:i]), f(heights[i + 1:]))''',
  [(("node.left = stack.pop()", "node.right = stack.pop()"), "misread"), (("            stack[-1].right = node", "            stack[-1].left = node"), "misread")],
  ["What are the left and the right part of the list?", "The same problem again, only smaller.", "The direct way: find the largest value, build both sides by calling the function again. The fast way keeps a stack of falling heights: smaller ones become the left child of a new larger one, and the new one is the right child of the last larger one."],
  [[[4, 7, 2, 9, 5]], [[3, 2, 1]]], ["9 is the root, 7 is on its left and 5 on its right.", "Each height hangs on the right of the one before."],
  lambda: [[[1]], [[1, 2]], [[2, 1]], [[1, 2, 3]], [[2, 1, 3]]] + [[random.sample(range(9 * n), n)] for n in (4, 6, 9, 15, 40, 1000)],
  ["1 <= len(heights) <= 1000"], "O(n)", "O(n)", nodes_out=True, kinds=[None])

E("number-of-laser-beams-in-a-bank", "thread-between-floors", "Threads between the Floors", "arrays", "matrix-walk",
  "`floors` holds one text per floor of a house, from top to bottom. A 1 is a hook, a 0 is nothing. A thread goes from every hook to every hook of the next floor below that has hooks. Floors without hooks are skipped. Return the number of threads.",
  '''
def f(floors):
    threads = above = 0
    for floor in floors:
        hooks = floor.count("1")
        # An empty floor changes nothing.
        if hooks:
            threads += above * hooks
            above = hooks
    return threads''', '''
def f(floors):
    full = [sum(map(int, floor)) for floor in floors if "1" in floor]
    return sum(a * b for a, b in zip(full, full[1:]))''',
  [(("        if hooks:\n            threads += above * hooks\n            above = hooks", "        threads += above * hooks\n        above = hooks"), "missed_empty"), (("above * hooks", "above + hooks"), "misread")],
  ["How many threads are there between a floor with 2 hooks and one with 3?", "2 * 3. What happens with an empty floor in between?", "Count the hooks of each floor. If there are any, multiply with the last count that was not 0, add it to the answer and remember the new count."],
  [[["0110", "0000", "1101"]], [["10", "00"]]], ["2 hooks above, 3 below.", "There is no second floor with hooks."],
  lambda: [[["1"]], [["0"]], [["1", "1", "1"]], [["11", "11"]], [["0", "1", "0", "0", "1"]]] + [[[word(m, "01" if i % 3 else "0") for i in range(n)]] for n, m in ((4, 3), (6, 5), (9, 4), (30, 20), (100, 200))],
  ["1 <= number of floors, length <= 500"], "O(rows * columns)", "O(1)")

E("find-the-pivot-integer", "balance-on-the-stairs", "The Balance Step", "binary-search", "search-the-answer",
  "A staircase has the steps 1 to `n`. Find the step `x` for which the sum of all steps from 1 to x equals the sum of all steps from x to n. Both sums contain x. Return x, or -1 if there is no such step.",
  '''
def f(n):
    total = n * (n + 1) // 2
    low, high = 1, n
    while low < high:
        x = (low + high) // 2
        if x * x < total:
            low = x + 1
        else:
            high = x
    # Both sums are equal exactly when x * x is the total.
    return low if low * low == total else -1''', '''
def f(n):
    return next((x for x in range(1, n + 1) if sum(range(1, x + 1)) == sum(range(x, n + 1))), -1)''',
  [(("low if low * low == total else -1", "low"), "missed_empty"), '''
def f(n):
    return next((x for x in range(1, n + 1) if sum(range(1, x)) == sum(range(x, n + 1))), -1)'''],
  ["Write both sums with the formula k * (k + 1) / 2. What is left?", "x * x must be n * (n + 1) / 2.", "Work out the total of 1 to n. Look for a whole number whose square is this total, by trying or with a binary search. If there is none, return -1."],
  [[49], [5]], ["1 to 35 and 35 to 49 both give 630.", "The total 15 is no square."],
  lambda: [[1], [2], [3], [4], [7], [8], [9], [48], [50], [288], [1000]], ["1 <= n <= 1000"], "O(log n)", "O(1)")

E("pairs-of-songs-with-total-durations-divisible-by-60", "full-minute-songs", "Two Songs, Full Minutes", "hashing", "counting",
  "`seconds` holds the length of each song. Return the number of pairs of songs whose lengths together make whole minutes, so the sum can be divided by 60. A pair is two different places in the list, and the order does not count.",
  '''
def f(seconds):
    count = [0] * 60
    pairs = 0
    for length in seconds:
        rest = length % 60
        # The second % 60 turns 60 into 0 when the rest is 0.
        pairs += count[(60 - rest) % 60]
        count[rest] += 1
    return pairs''', '''
def f(seconds):
    return sum((a + b) % 60 == 0 for a, b in combinations(seconds, 2))''',
  [(("count[(60 - rest) % 60]", "(count[60 - rest] if rest else 0)"), "missed_empty"), (("        pairs += count[(60 - rest) % 60]\n        count[rest] += 1", "        count[rest] += 1\n        pairs += count[(60 - rest) % 60]"), "wrong_order")],
  ["Which part of a length matters?", "Only the rest after dividing by 60.", "Count how often each rest came so far. A song with rest 25 needs one with rest 35. Rests 0 and 30 pair with themselves. Look first, then count the song."],
  [[[45, 75, 120, 60, 15]], [[50, 50]]], ["45 with 75, 45 with 15, and 120 with 60.", "100 seconds are no whole minutes."],
  lambda: [[[60]], [[60, 60, 60]], [[30, 30]], [[30, 90, 150, 1]], [[1, 59]]] + [[[r(1, 20) * 10 for _ in range(n)]] for n in (4, 8, 15, 40)] + [[ints(n, 1, 500)] for n in (60, 9000)],
  ["1 <= len(seconds) <= 60000", "1 <= seconds[i] <= 500"], "O(n)", "O(1)")

E("number-of-segments-in-a-string", "count-the-spoken-words", "Count the Words", "arrays", "one-pass",
  "Return the number of words in `text`. A word is a row of characters without a space. There can be several spaces in a row, and spaces at the start or the end.",
  '''
def f(text):
    words = 0
    before = " "
    for c in text:
        # A word starts where a space ends.
        if c != " " and before == " ":
            words += 1
        before = c
    return words''', '''
def f(text):
    return len(text.split())''',
  ['''
def f(text):
    return text.count(" ") + 1''', (('before = " "', 'before = ""'), "missed_empty")],
  ["How do you recognise the start of a word?", "A character that is no space, right after a space or at the very start.", "Walk through the text and remember the character before. Start with a space, so that the first word counts too. Count every start of a word."],
  [["the  red kite, up!"], ["   "]], ["the, red, kite, and up!", "Only spaces."],
  lambda: [[""], ["a"], [" a"], ["a "], ["a b"], ["a   b  c "]] + [[word(n, "ab ,  ")] for n in (6, 10, 20, 60, 300)],
  ["0 <= len(text) <= 300"], "O(n)", "O(1)")

E("minimum-deletions-to-make-string-balanced", "all-a-before-b", "Apples before Bananas", "dynamic-programming", "state-dp",
  "A conveyor belt carries apples `a` and bananas `b`, given as a text. Take off as few fruits as possible so that no banana stands before an apple. Return the number of fruits that you take off.",
  '''
def f(belt):
    bananas = removed = 0
    for fruit in belt:
        if fruit == "b":
            bananas += 1
        else:
            # Either this apple goes, or all bananas before it.
            removed = min(removed + 1, bananas)
    return removed''', '''
def f(belt):
    return min(belt[:i].count("b") + belt[i:].count("a") for i in range(len(belt) + 1))''',
  [(("min(removed + 1, bananas)", "removed + 1"), "misread"), (("min(removed + 1, bananas)", "min(removed + 1, bananas - 1)"), "off_by_one")],
  ["What does the belt look like at the end?", "First only apples, then only bananas. Somewhere there is a border.", "One way: try every border and count the bananas before it and the apples behind it. In one walk: for each apple take the cheaper choice, remove it or all bananas so far."],
  [["abbaab"], ["aabb"]], ["Take off the two bananas in the middle, or the two apples after them.", "It is right already."],
  lambda: [["a"], ["b"], ["ba"], ["bbaa"], ["bababa"], ["aaab"]] + [[word(n, "ab")] for n in (6, 9, 15, 40, 90)] + [[word(20000, "ab")]],
  ["1 <= len(belt) <= 100000"], "O(n)", "O(1)")

E("sum-of-all-odd-length-subarrays", "odd-size-boxes-sum", "The Sum of All Odd Pieces", "arrays", "prefix-sum",
  "Look at all pieces of the list `weights` that have an odd length: 1, 3, 5 and so on. A piece is a part without gaps. Return the sum of the sums of all these pieces.",
  '''
def f(weights):
    total = 0
    n = len(weights)
    for i, weight in enumerate(weights):
        # So many pieces contain place i. Half of them, rounded up, are odd.
        pieces = (i + 1) * (n - i)
        total += (pieces + 1) // 2 * weight
    return total''', '''
def f(weights):
    n = len(weights)
    return sum(sum(weights[i:i + size]) for size in range(1, n + 1, 2) for i in range(n - size + 1))''',
  [(("(pieces + 1) // 2", "pieces // 2"), "off_by_one"), (("(pieces + 1) // 2 * weight", "pieces * weight"), "misread")],
  ["In how many pieces does one place appear?", "It has i + 1 possible starts and n - i possible ends.", "The simple way adds up every odd piece. The fast way counts for each place how many pieces contain it: (i + 1) * (n - i). Half of these, rounded up, have an odd length."],
  [[[2, 6, 3]], [[4, 5]]], ["2 + 6 + 3 for single ones, and 11 for all three.", "Only the single ones: 9."],
  lambda: [[[7]], [[1, 1, 1, 1]], [[1, 0, 0]], [[0, 9, 0, 0]]] + [[ints(n, 1, 50)] for n in (3, 5, 6, 9, 20, 60)] + [[ints(5000, 1, 1000)]],
  ["1 <= len(weights) <= 10000", "0 <= weights[i] <= 1000"], "O(n)", "O(1)")

E("solving-questions-with-brainpower", "tiring-puzzles", "Puzzles That Make You Tired", "dynamic-programming", "linear-dp",
  "Puzzles come one after the other. `puzzles[i]` is `[points, rest]`. If you solve puzzle i, you get its points, but you must skip the next `rest` puzzles. You may also skip a puzzle without solving it. Return the most points you can get.",
  '''
def f(puzzles):
    n = len(puzzles)
    # best[i] is the most points from puzzle i to the end.
    best = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        points, rest = puzzles[i]
        after = min(n, i + rest + 1)
        best[i] = max(best[i + 1], points + best[after])
    return best[0]''', '''
def f(puzzles):
    n = len(puzzles)
    # points[i] is the most you can have when you arrive at puzzle i.
    points = [0] * (n + 1)
    for i, (gain, rest) in enumerate(puzzles):
        points[i + 1] = max(points[i + 1], points[i])
        after = min(n, i + 1 + rest)
        points[after] = max(points[after], points[i] + gain)
    return points[n]''',
  [(("i + rest + 1", "i + rest"), "off_by_one"), '''
def f(puzzles):
    i = total = 0
    while i < len(puzzles):
        total += puzzles[i][0]
        i += puzzles[i][1] + 1
    return total'''],
  ["What do you have to know to decide about puzzle i?", "The best result from the later puzzles.", "Go from the last puzzle to the first. For each one compare two choices: skip it and take the best from i + 1, or solve it and add the best from i + rest + 1."],
  [[[[4, 2], [5, 1], [3, 0], [6, 3]]], [[[1, 1], [9, 5]]]], ["Solve puzzles 1 and 3 for 5 + 6.", "Skip the first one."],
  lambda: [[[[3, 9]]], [[[1, 0], [1, 0], [1, 0]]], [[[5, 1], [9, 1], [5, 1]]], [[[2, 5], [1, 1], [1, 1]]]] + [[[[r(1, 20), r(0, 4)] for _ in range(n)]] for n in (4, 7, 12, 40, 90)] + [[[[r(1, 10**5), r(1, 60)] for _ in range(6000)]]],
  ["1 <= len(puzzles) <= 100000", "0 <= rest <= 100000"], "O(n)", "O(n)")

E("max-sum-of-a-pair-with-equal-sum-of-digits", "digit-twin-tickets", "Tickets with the Same Digit Sum", "hashing", "group-by-key",
  "Lottery tickets have positive numbers. Two tickets match if the digits of both numbers have the same sum. Return the largest possible sum of the numbers of two different tickets that match, or -1 if no two match.",
  '''
def f(tickets):
    largest = {}
    best = -1
    for number in tickets:
        key = sum(int(digit) for digit in str(number))
        if key in largest:
            best = max(best, largest[key] + number)
        # Only the largest ticket of each digit sum can help later.
        largest[key] = max(largest.get(key, 0), number)
    return best''', '''
def f(tickets):
    def digits(n):
        return n % 10 + digits(n // 10) if n else 0
    return max((a + b for a, b in combinations(tickets, 2) if digits(a) == digits(b)), default=-1)''',
  [(("largest[key] = max(largest.get(key, 0), number)", "largest[key] = number"), "misread"), (("best = -1", "best = 0"), "missed_empty")],
  ["Which earlier ticket is the best partner for a new one?", "The largest one with the same digit sum.", "Keep a dictionary from digit sum to the largest ticket so far. For each ticket, look for a partner first, then update the dictionary."],
  [[[53, 17, 80, 35, 62]], [[10, 20, 30]]], ["53, 17, 80, 35 and 62 all have the digit sum 8. 80 + 62 is the largest.", "The digit sums are 1, 2 and 3."],
  lambda: [[[5]], [[4, 4]], [[12, 21, 3]], [[99, 9, 18]], [[100, 1, 10]]] + [[ints(n, 1, 300)] for n in (4, 8, 15, 40, 90)] + [[ints(9000, 1, 10**9)]],
  ["1 <= len(tickets) <= 100000", "1 <= tickets[i] <= 1000000000"], "O(n)", "O(1)")

E("check-if-a-word-occurs-as-a-prefix-of-any-word-in-a-sentence", "word-starts-with", "Which Word Starts Like This?", "others", "text-matching",
  "The words of `sentence` are separated by single spaces. Return the place of the first word that starts with `start`, counted from 1. If there is none, return -1.",
  '''
def f(sentence, start):
    for place, word in enumerate(sentence.split(), 1):
        if word.startswith(start):
            return place
    return -1''', '''
def f(sentence, start):
    at = (" " + sentence).find(" " + start)
    return -1 if at < 0 else (" " + sentence)[:at + 1].count(" ")''',
  [(("word.startswith(start)", "start in word"), "misread"), (("enumerate(sentence.split(), 1)", "enumerate(sentence.split())"), "off_by_one")],
  ["Is it enough if the text appears somewhere in a word?", "No, only at its start.", "Split the sentence at the spaces and number the words from 1. Return the first number whose word starts with the text."],
  [["my tea and a teapot", "teap"], ["the outside", "side"]], ["tea is too short, teapot fits.", "side stands only at the end of a word."],
  lambda: [["a", "a"], ["a", "b"], ["ab a", "a"], ["b ab", "a"], ["ab abc abcd", "abcd"]] + [[" ".join(words(n, 5, "ab")), word(r(1, 3), "ab")] for n in (3, 5, 8, 14, 25)],
  ["1 <= len(sentence) <= 100", "1 <= len(start) <= 10"], "O(n)", "O(n)")

E("push-dominoes", "falling-dominoes-row", "The Row of Dominoes", "two-pointers", "same-direction",
  "Dominoes stand in a row. In `row`, `L` was pushed to the left, `R` was pushed to the right, and `.` stands upright. A falling domino pushes the next one in its direction, one per second. If an upright domino is pushed from both sides in the same second, it stays upright. A falling domino does not change any more. Return the row at the end.",
  '''
def f(row):
    # A pushed domino on each side makes the ends like the middle.
    row = "L" + row + "R"
    result = []
    left = 0
    for right in range(1, len(row)):
        if row[right] == ".":
            continue
        gap = right - left - 1
        if left > 0:
            result.append(row[left])
        if row[left] == row[right]:
            result.append(row[left] * gap)
        elif row[left] == "R":
            result.append("R" * (gap // 2) + "." * (gap % 2) + "L" * (gap // 2))
        else:
            result.append("." * gap)
        left = right
    return "".join(result)''', '''
def f(row):
    while True:
        new = list(row)
        for i, c in enumerate(row):
            if c == ".":
                from_left = i > 0 and row[i - 1] == "R"
                from_right = i < len(row) - 1 and row[i + 1] == "L"
                if from_left != from_right:
                    new[i] = "R" if from_left else "L"
        if new == list(row):
            return row
        row = "".join(new)''',
  [(('"." * (gap % 2) + ', ""), "off_by_one"), (('result.append("." * gap)', 'result.append("L" * gap)'), "misread")],
  ["Look only at the upright ones between two pushed dominoes. Which cases are there?", "Same direction: all fall that way. R then L: they meet in the middle. L then R: nothing moves.", "Add an L in front and an R at the end. Go from one pushed domino to the next and fill the gap by its case. With R and L, half falls each way, and an odd one in the middle stays."],
  [["..R...L.R"], ["L.R"]], ["R and L meet, the middle one stays. The two at the start stay too.", "Nobody pushes the middle one."],
  lambda: [["."], ["R."], [".L"], ["RL"], ["R.L"], ["R..L"], ["RR.L"], ["...."]] + [[word(n, "..LR.")] for n in (6, 10, 20, 60, 90, 9000)],
  ["1 <= len(row) <= 100000"], "O(n)", "O(n)")

# ---------------------------------------------------------------- 10
E("divide-two-integers", "share-without-dividing", "Sharing without Dividing", "others", "bit-tricks",
  "Divide `total` by `parts`, but without the signs `*`, `/` and `%`. Cut off everything after the decimal point, so 7 / -2 gives -3. Results above 2147483647 become 2147483647. `parts` is never 0.",
  '''
def f(total, parts):
    negative = (total < 0) != (parts < 0)
    left, part = abs(total), abs(parts)
    result = 0
    for bit in range(31, -1, -1):
        # Take part away 2 ** bit times at once.
        if part << bit <= left:
            left -= part << bit
            result += 1 << bit
    if negative:
        result = -result
    return min(result, 2147483647)''', '''
def f(total, parts):
    result = abs(total) // abs(parts)
    if total * parts < 0:
        result = -result
    return min(result, 2**31 - 1)''',
  [(("part << bit <= left", "part << bit < left"), "off_by_one"), (("min(result, 2147483647)", "result"), "misread"), '''
def f(total, parts):
    return min(total // parts, 2147483647)'''],
  ["Taking parts away one at a time is too slow. How can you take many at once?", "Shift: parts << 3 is 8 times parts.", "Work without signs first. Go from the highest bit to the lowest. If parts << bit still fits, take it away and add 1 << bit to the result. At the end put the sign back and check the limit."],
  [[47, 6], [-29, 4]], ["7 times 6 is 42.", "-7.25 becomes -7."],
  lambda: [[0, 5], [1, 1], [5, 9], [-2147483648, -1], [-2147483648, 1], [2147483647, 2], [-7, -7], [9, -3], [8, -3]] + [[r(-10**9, 10**9), r(1, 10**k)] for k in (1, 3, 6)] + [[r(-10**4, 10**4), -r(1, 99)]],
  ["-2147483648 <= total, parts <= 2147483647", "parts is not 0"], "O(1)", "O(1)")

E("subtract-the-product-and-sum-of-digits-of-an-integer", "times-minus-plus", "Times Minus Plus", "others", "simulation",
  "Multiply all digits of the positive number `n`. Also add up all its digits. Return the product minus the sum.",
  '''
def f(n):
    product, total = 1, 0
    while n:
        n, digit = divmod(n, 10)
        product *= digit
        total += digit
    return product - total''', '''
def f(n):
    digits = [int(d) for d in str(n)]
    return reduce(lambda a, b: a * b, digits) - sum(digits)''',
  [(("product, total = 1, 0", "product, total = 0, 0"), "wrong_start"), (("product - total", "total - product"), "misread")],
  ["With which value must a product start?", "With 1, because 0 would stay 0 for ever.", "Take the digits off with divmod(n, 10). Multiply each one into the product and add it to the sum. Return the difference."],
  [[352], [70]], ["30 - 10 = 20.", "0 - 7 = -7."],
  lambda: [[1], [9], [10], [11], [99], [123], [4021], [99999], [100000], [r(100, 999)], [r(10**4, 10**5)]],
  ["1 <= n <= 100000"], "O(log n)", "O(1)")

def hill(n):
    k = r(1, n - 2)
    return sorted(random.sample(range(9 * n), k)) + [9 * n] + sorted(random.sample(range(9 * n), n - k - 1), reverse=True)

E("valid-mountain-array", "real-hill-hike", "Is It a Real Hill?", "two-pointers", "opposite-ends",
  "A hiker notes the height after every kilometre. The walk is a real hill if the heights first rise all the time and then fall all the time. Both parts must exist, and two equal heights in a row are not allowed. Return True or False.",
  '''
def f(heights):
    n = len(heights)
    top = 0
    while top + 1 < n and heights[top] < heights[top + 1]:
        top += 1
    # The top must not be the first or the last point.
    if top == 0 or top == n - 1:
        return False
    while top + 1 < n and heights[top] > heights[top + 1]:
        top += 1
    return top == n - 1''', '''
def f(heights):
    steps = [(b > a) - (b < a) for a, b in zip(heights, heights[1:])]
    return 1 in steps and -1 in steps and 0 not in steps and steps == sorted(steps, reverse=True)''',
  [(("    if top == 0 or top == n - 1:\n        return False\n", ""), "missed_empty"), (("heights[top] > heights[top + 1]", "heights[top] >= heights[top + 1]"), "off_by_one")],
  ["Walk up as long as you can. Where must you stand then?", "On a top that is neither the first nor the last point.", "Go up while the next height is larger. Check that you moved and that you are not at the end. Then go down while the next height is smaller. The answer is True if you reach the last point."],
  [[[2, 5, 9, 4]], [[3, 6, 6, 1]]], ["Up to 9, then down.", "6 and 6 are equal."],
  lambda: [[[1]], [[1, 2]], [[1, 2, 3]], [[3, 2, 1]], [[1, 2, 1]], [[1, 3, 2, 3]], [[5, 5, 5]], [[]]] + [[hill(n)] for n in (4, 7, 15, 40, 5000)] + [[hill(9) + [500]]],
  ["0 <= len(heights) <= 10000"], "O(n)", "O(1)")

E("number-of-enclaves", "trapped-sheep-meadow", "Trapped on the Meadow", "graphs", "flood-fill",
  "A map is a grid with 1 for land and 0 for water. From a land field you can walk up, down, left or right to another land field, or off the map if you stand at the edge. Return the number of land fields from which you can never walk off the map.",
  '''
def f(land):
    rows, columns = len(land), len(land[0])
    land = [row[:] for row in land]
    edge = [(i, j) for i in range(rows) for j in range(columns) if i in (0, rows - 1) or j in (0, columns - 1)]
    # Turn all land that is connected with the edge into water.
    stack = [(i, j) for i, j in edge if land[i][j]]
    while stack:
        i, j = stack.pop()
        if 0 <= i < rows and 0 <= j < columns and land[i][j]:
            land[i][j] = 0
            stack += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
    return sum(map(sum, land))''', '''
def f(land):
    n, m = len(land), len(land[0])
    boss = list(range(n * m + 1))
    def find(x):
        while boss[x] != x:
            boss[x] = boss[boss[x]]
            x = boss[x]
        return x
    for i in range(n):
        for j in range(m):
            if land[i][j]:
                for a, b in ((i + 1, j), (i, j + 1), (i - 1, j), (i, j - 1)):
                    if not (0 <= a < n and 0 <= b < m):
                        boss[find(i * m + j)] = find(n * m)
                    elif land[a][b]:
                        boss[find(i * m + j)] = find(a * m + b)
    return sum(land[i][j] and find(i * m + j) != find(n * m) for i in range(n) for j in range(m))''',
  [(("i in (0, rows - 1) or j in (0, columns - 1)", "i in (0, rows - 1)"), "misread"), '''
def f(land):
    return sum(sum(row[1:-1]) for row in land[1:-1])'''],
  ["Which land is easy to recognise as not trapped?", "Land at the edge, and everything connected with it.", "Start a flood fill from every land field at the edge and turn what it reaches into water. Count the land that is left."],
  [[[[0, 0, 0, 0], [0, 1, 1, 0], [0, 0, 0, 1], [1, 1, 0, 0]]], [[[1, 1], [1, 0]]]], ["The two fields in the middle have water around them.", "Every field is at the edge."],
  lambda: [[[[0]]], [[[1]]], [[[0, 0, 0], [0, 1, 0], [0, 0, 0]]], [[[0, 1, 0], [0, 1, 0], [0, 0, 0]]], [[[0, 0, 0], [1, 1, 0], [0, 0, 0]]]] + [[[[int(random.random() < p) for _ in range(m)] for _ in range(n)]] for n, m, p in ((5, 5, .4), (6, 8, .45), (9, 9, .45), (14, 14, .4), (80, 80, .4))],
  ["1 <= rows, columns <= 500"], "O(rows * columns)", "O(rows * columns)")

E("reverse-string-ii", "turn-every-second-block", "Turn Every Second Block", "two-pointers", "opposite-ends",
  "Cut `text` into blocks of `k` characters. Reverse the first block, leave the second, reverse the third, leave the fourth, and so on. The last block may be shorter and follows the same rule. Return the new text.",
  '''
def f(text, k):
    chars = list(text)
    for start in range(0, len(chars), 2 * k):
        # A slice that is too long simply ends at the last character.
        chars[start:start + k] = chars[start:start + k][::-1]
    return "".join(chars)''', '''
def f(text, k):
    blocks = [text[i:i + k] for i in range(0, len(text), k)]
    return "".join(block if i % 2 else block[::-1] for i, block in enumerate(blocks))''',
  [(("range(0, len(chars), 2 * k)", "range(0, len(chars), k)"), "misread"), (("range(0, len(chars), 2 * k)", "range(0, len(chars) - k + 1, 2 * k)"), "missed_empty")],
  ["At which places do the blocks start that you have to reverse?", "At 0, 2k, 4k and so on.", "Go through the starts in steps of 2 * k and reverse the k characters from there. Slices never fail at the end of the text, so the short last block needs no special case."],
  [["marigold", 3], ["xy", 5]], ["mar and ld are reversed, igo stays.", "The only block is short, and it is reversed."],
  lambda: [["a", 1], ["ab", 1], ["ab", 2], ["abcd", 2], ["abcdefg", 2]] + [[word(n, "abcdefg"), k] for n, k in ((5, 3), (9, 2), (15, 4), (40, 7), (90, 100), (9000, 11))],
  ["1 <= len(text) <= 10000", "1 <= k <= 10000"], "O(n)", "O(n)")

E("average-salary-excluding-the-minimum-and-maximum-salary", "fair-judge-score", "The Fair Judges", "arrays", "one-pass",
  "Judges give different points. To be fair, the lowest and the highest value do not count. Return the average of all others, rounded to 5 decimals.",
  '''
def f(points):
    total = sum(points) - min(points) - max(points)
    return round(total / (len(points) - 2), 5)''', '''
def f(points):
    middle = sorted(points)[1:-1]
    return round(sum(middle) / len(middle), 5)''',
  [(("(len(points) - 2)", "len(points)"), "off_by_one"), ((" - max(points)", ""), "misread")],
  ["How many values are left?", "Two fewer than before.", "Take the sum, subtract the smallest and the largest value and divide by the number of values minus 2."],
  [[[7, 2, 10, 5]], [[6, 9, 1]]], ["(7 + 5) / 2 = 6.", "Only 6 is left."],
  lambda: [[[1, 2, 3]], [[3, 2, 1]], [[1, 2, 4, 8]], [[10, 20, 30, 41, 50]]] + [[random.sample(range(1, 10**4), n)] for n in (4, 5, 6, 9, 20, 60, 100)],
  ["3 <= len(points) <= 100", "All values are different"], "O(n)", "O(1)")

E("sort-array-by-increasing-frequency", "rare-stamps-first", "Rare Stamps First", "hashing", "counting",
  "A collector sorts stamps by their kind number. Kinds with fewer stamps come first. If two kinds have equally many, the larger number comes first. All stamps of a kind stay together. Return the sorted list.",
  '''
def f(stamps):
    count = Counter(stamps)
    # The minus sign puts the larger number first in a tie.
    return sorted(stamps, key=lambda kind: (count[kind], -kind))''', '''
def f(stamps):
    result = []
    for size in range(1, len(stamps) + 1):
        for kind in sorted(set(stamps), reverse=True):
            if stamps.count(kind) == size:
                result += [kind] * size
    return result''',
  [(("(count[kind], -kind)", "(count[kind], kind)"), "wrong_order"), (("(count[kind], -kind)", "count[kind]"), "wrong_order")],
  ["By which two things do you sort?", "First by the count, then by the number, from large to small.", "Count the kinds. Sort with a pair as key: the count and the negative number."],
  [[[4, 9, 4, 2, 9, 7]], [[1, 1, 1]]], ["7 and 2 appear once, 9 and 4 twice.", "Only one kind."],
  lambda: [[[1]], [[1, 2]], [[2, 2, 1]], [[-1, 1, -6, 4, 5, -6, 1, 4, 1]], [[3, 1, 3, 1]]] + [[ints(n, -m, m)] for n, m in ((5, 2), (8, 3), (14, 5), (40, 9), (100, 30))],
  ["1 <= len(stamps) <= 100", "-100 <= stamps[i] <= 100"], "O(n log n)", "O(n)")

def nested(depth):
    return word(r(0, 2), "abcd") + "".join("(" + nested(depth - 1) + ")" + word(r(0, 2), "abcd") for _ in range(r(0, 2))) if depth else word(r(0, 3), "abcd")

E("reverse-substrings-between-each-pair-of-parentheses", "mirror-brackets-text", "Mirrors in Brackets", "stack", "matching-stack",
  "`text` has small letters and correct pairs of brackets. Each pair turns round everything inside it. Start with the innermost pair. Return the text at the end, without any brackets.",
  '''
def f(text):
    stack = [""]
    for c in text:
        if c == "(":
            stack.append("")
        elif c == ")":
            inner = stack.pop()
            # The part around it goes on with the turned text.
            stack[-1] += inner[::-1]
        else:
            stack[-1] += c
    return stack[0]''', '''
def f(text):
    while "(" in text:
        end = text.index(")")
        start = text.rindex("(", 0, end)
        text = text[:start] + text[start + 1:end][::-1] + text[end + 1:]
    return text''',
  [(("inner[::-1]", "inner"), "misread"), '''
def f(text):
    out, inside = "", False
    part = ""
    for c in text:
        if c == "(":
            out, part, inside = out + part, "", True
        elif c == ")":
            out, part = out + part[::-1], ""
        else:
            part += c
    return out + part'''],
  ["Which bracket pair can you finish first?", "The one that closes first. A stack keeps the texts that are still open.", "Start a new empty text at every opening bracket. At a closing bracket take the top text off, turn it round and add it to the text below."],
  [["a(bc(de)f)g"], ["(tac)"]], ["de becomes ed first. Then bcedf becomes fdecb.", "tac becomes cat."],
  lambda: [["a"], ["()"], ["((ab))"], ["(ab)(cd)"], ["(a(b)c)"]] + [[nested(d)] for d in (2, 2, 3, 3, 4, 4)] + [["(" * 150 + "abc" + ")" * 150]],
  ["0 <= len(text) <= 2000"], "O(n * n)", "O(n)")

E("largest-3-same-digit-number-in-string", "triple-digit-plate", "The Largest Triple", "arrays", "one-pass",
  "Look at the digits in the text `digits`. A triple is three equal digits directly next to each other, like 777. Return the largest triple as a text, or an empty text if there is none.",
  '''
def f(digits):
    best = ""
    for i in range(len(digits) - 2):
        part = digits[i:i + 3]
        # Texts of the same length compare like numbers.
        if part[0] == part[1] == part[2] and part > best:
            best = part
    return best''', '''
def f(digits):
    return next((d * 3 for d in "9876543210" if d * 3 in digits), "")''',
  [(("range(len(digits) - 2)", "range(len(digits) - 3)"), "off_by_one"), (("part[0] == part[1] == part[2]", "part[0] == part[2]"), "misread")],
  ["How many different triples are there?", "Only ten. Or look at every group of three neighbours.", "Go through all places with two more digits behind them. If all three are equal, keep the larger text. Or try 999, 888 and so on, and return the first one in the text."],
  [["5333812224"], ["112233"]], ["333 is larger than 222.", "No digit stands three times in a row."],
  lambda: [["000"], ["777"], ["7977"], ["1000"], ["4444"], ["111999"], ["999111"]] + [[word(n, "0012")] for n in (5, 9, 20, 60, 1000)],
  ["3 <= len(digits) <= 1000"], "O(n)", "O(1)")

E("minimum-number-of-pushes-to-type-word-ii", "own-phone-keyboard", "Your Own Keypad", "greedy", "sort-then-pick",
  "An old phone has 8 keys for letters. You may choose which letters go on which key, and in which order. The first letter of a key needs 1 push, the second 2 pushes, and so on. Every letter goes on exactly one key. Return the smallest number of pushes to type `text`.",
  '''
def f(text):
    pushes = 0
    # The most frequent letters get the first places.
    for i, count in enumerate(sorted(Counter(text).values(), reverse=True)):
        pushes += count * (i // 8 + 1)
    return pushes''', '''
def f(text):
    counts = sorted(text.count(c) for c in set(text))
    pushes, cost, room = 0, 1, 8
    while counts:
        pushes += counts.pop() * cost
        room -= 1
        if room == 0:
            cost, room = cost + 1, 8
    return pushes''',
  [((", reverse=True", ""), "wrong_order"), (("i // 8 + 1", "(i + 1) // 8 + 1"), "off_by_one")],
  ["How many letters can be typed with only one push?", "8, one for each key. Which letters should that be?", "Count the letters and sort the counts from large to small. The first 8 cost 1 push each time, the next 8 cost 2, and so on."],
  [["banana"], ["abcdefghii"]], ["Three letters, each first on its key.", "i and seven others cost 1, one letter costs 2: 9 + 2."],
  lambda: [["a"], ["zzzz"], ["abcdefgh"], ["abcdefghi"], ["abcdefghijklmnopqrstuvwxyz"]] + [[word(n, "abcdefghijklmnopqrst")] for n in (9, 20, 40, 90, 9000)],
  ["1 <= len(text) <= 100000, only lower-case letters"], "O(n)", "O(1)")

E("maximum-erasure-value", "no-repeat-shopping", "Points without Repeats", "sliding-window", "stretching-window",
  "Cards with positive points lie in a row. Take a piece of the row without gaps in which no value appears twice. Return the largest possible sum of such a piece.",
  '''
def f(cards):
    seen = set()
    total = best = start = 0
    for value in cards:
        # Drop cards at the front until the new value is unique.
        while value in seen:
            seen.remove(cards[start])
            total -= cards[start]
            start += 1
        seen.add(value)
        total += value
        best = max(best, total)
    return best''', '''
def f(cards):
    best = 0
    for i in range(len(cards)):
        part = []
        for value in cards[i:]:
            if value in part:
                break
            part.append(value)
            best = max(best, sum(part))
    return best''',
  [(("while value in seen", "if value in seen"), "wrong_loop"), '''
def f(cards):
    return sum(set(cards))'''],
  ["What do you do when a value comes a second time?", "Drop cards at the front until the first copy is gone.", "Keep a window, the set of its values and their sum. Before you add a card, remove cards from the front while the value is still in the set. Keep the largest sum."],
  [[[5, 3, 8, 3, 9, 4]], [[6, 6]]], ["8 + 3 + 9 + 4 = 24.", "Only one 6 at a time."],
  lambda: [[[1]], [[1, 2, 3]], [[1, 2, 1]], [[9, 1, 1, 9]], [[4, 2, 4, 5, 6]]] + [[ints(n, 1, m)] for n, m in ((6, 4), (12, 6), (30, 12), (80, 30), (9000, 5000))],
  ["1 <= len(cards) <= 100000", "1 <= cards[i] <= 10000"], "O(n)", "O(n)")

E("special-positions-in-a-binary-matrix", "lonely-lighthouse", "The Lonely Lighthouses", "arrays", "matrix-walk",
  "A sea map is a grid. 1 is a lighthouse, 0 is water. A lighthouse is lonely if there is no other lighthouse in its row and none in its column. Return the number of lonely lighthouses.",
  '''
def f(sea):
    rows = [sum(row) for row in sea]
    columns = [sum(column) for column in zip(*sea)]
    lonely = 0
    for i, row in enumerate(sea):
        for j, light in enumerate(row):
            if light and rows[i] == 1 and columns[j] == 1:
                lonely += 1
    return lonely''', '''
def f(sea):
    turned = [list(c) for c in zip(*sea)]
    return sum(row.count(1) == 1 and turned[row.index(1)].count(1) == 1 for row in sea)''',
  [(("rows[i] == 1 and columns[j] == 1", "rows[i] == 1"), "misread"), (("rows[i] == 1 and columns[j] == 1", "(rows[i] == 1 or columns[j] == 1)"), "misread")],
  ["What do you have to know about the row and the column?", "Whether their sum is exactly 1.", "Work out the sums of all rows and columns first. A 1 is lonely if both sums are 1."],
  [[[[0, 1, 0], [0, 0, 1], [0, 0, 1]]], [[[1, 0], [0, 1]]]], ["The two in the last column see each other.", "Both are lonely."],
  lambda: [[[[1]]], [[[0]]], [[[1, 1]]], [[[1], [1]]], [[[0, 0, 1], [1, 0, 0], [0, 1, 0]]]] + [[[[int(random.random() < p) for _ in range(m)] for _ in range(n)]] for n, m, p in ((3, 4, .3), (5, 5, .2), (8, 6, .15), (20, 20, .05), (100, 100, .01))],
  ["1 <= rows, columns <= 100"], "O(rows * columns)", "O(rows + columns)")

E("k-th-symbol-in-grammar", "zero-one-family-line", "The Family of Zeros and Ones", "others", "bit-tricks",
  "Row 1 is just `0`. To get the next row, replace each 0 by `0 1` and each 1 by `1 0`. Return the `k`-th sign of row `n`. Both count from 1.",
  '''
def f(n, k):
    if n == 1:
        return 0
    parent = f(n - 1, (k + 1) // 2)
    # The first child is like the parent, the second one is the opposite.
    return parent if k % 2 == 1 else 1 - parent''', '''
def f(n, k):
    return bin(k - 1).count("1") % 2''',
  [(("k % 2 == 1", "k % 2 == 0"), "misread"), (("(k + 1) // 2", "max(1, k // 2)"), "off_by_one")],
  ["Row 30 has more than 500 million signs. From which sign of the row above does the k-th one come?", "From number (k + 1) // 2.", "Ask for the parent in the row above. If k is odd, the sign is the same as the parent, otherwise the opposite. Row 1 ends the questions."],
  [[4, 6], [3, 2]], ["Row 4 is 0 1 1 0 1 0 0 1.", "Row 3 is 0 1 1 0."],
  lambda: [[1, 1], [2, 1], [2, 2], [3, 1], [3, 3], [4, 8], [5, 11], [30, 1], [30, 2**29], [30, r(1, 2**29)], [20, r(1, 2**19)]],
  ["1 <= n <= 30", "1 <= k <= 2 to the power of (n - 1)"], "O(n)", "O(n)")

E("minimum-cost-to-cut-a-stick", "saw-the-long-board", "Sawing the Board", "dynamic-programming", "interval-dp",
  "A board is `n` metres long, and it must be sawn at all places in `marks`, given in metres from the left end. A cut costs as much as the length of the piece that you are sawing. You may choose the order. Return the smallest total cost.",
  '''
def f(n, marks):
    places = [0, *sorted(marks), n]
    @cache
    def cost(left, right):
        # No mark between the two ends: nothing to saw.
        if right - left < 2:
            return 0
        cheapest = min(cost(left, i) + cost(i, right) for i in range(left + 1, right))
        return places[right] - places[left] + cheapest
    return cost(0, len(places) - 1)''', '''
def f(n, marks):
    p = [0, *sorted(marks), n]
    m = len(p)
    best = [[0] * m for _ in range(m)]
    for size in range(2, m):
        for a in range(m - size):
            b = a + size
            best[a][b] = p[b] - p[a] + min(best[a][i] + best[i][b] for i in range(a + 1, b))
    return best[0][-1]''',
  [(("sorted(marks)", "marks"), "wrong_order"), '''
def f(n, marks):
    pieces, total = [0, n], 0
    for mark in marks:
        i = bisect_left(pieces, mark)
        total += pieces[i] - pieces[i - 1]
        pieces.insert(i, mark)
    return total'''],
  ["After the first cut there are two pieces. How do they depend on each other?", "Not at all. So the same question comes up for each piece.", "Sort the marks and add both ends. For a piece between two places, try every mark in it as the first cut: the length plus the best cost of both parts. Remember the results."],
  [[10, [3, 5, 8]], [6, [2]]], ["Saw at 5 for 10, then both halves for 5 each.", "One cut through the whole board."],
  lambda: [[2, [1]], [7, [1, 3, 4, 5]], [9, [5, 6, 1, 4, 2]], [10, [9, 8, 7]]] + [[n, random.sample(range(1, n), k)] for n, k in ((12, 4), (20, 6), (50, 9), (200, 15), (9000, 40), (10**6, 70))],
  ["2 <= n <= 1000000", "1 <= len(marks) <= 100, all different"], "O(m * m * m)", "O(m * m)")

E("longest-subarray-with-maximum-bitwise-and", "brightest-lamp-row", "The Longest Row of the Best", "others", "bit-tricks",
  "For each piece of the list without gaps, combine all its numbers with bitwise AND. Find the largest value that any piece can reach. Return the length of the longest piece with this value.",
  '''
def f(numbers):
    # AND never makes a number larger, so the largest number itself is the best value.
    best = max(numbers)
    longest = run = 0
    for number in numbers:
        run = run + 1 if number == best else 0
        longest = max(longest, run)
    return longest''', '''
def f(numbers):
    found = {}
    for i in range(len(numbers)):
        value = numbers[i]
        for j in range(i, len(numbers)):
            value &= numbers[j]
            found[value] = max(found.get(value, 0), j - i + 1)
    return found[max(found)]''',
  [(("    return longest", "    return numbers.count(best)"), "misread"), (("else 0", "else run"), "pointer_not_moved")],
  ["Can a & b be larger than a?", "No. So the best value is the largest number, and only copies of it keep this value.", "Find the largest number. Then look for the longest row of this number without a gap."],
  [[[3, 7, 7, 5, 7]], [[4, 2, 1]]], ["7 and 7 stand side by side.", "4 alone."],
  lambda: [[[1]], [[2, 2, 2]], [[6, 6, 7]], [[8, 1, 8, 8, 8, 8]], [[5, 5, 3, 5]]] + [[ints(n, 1, m)] for n, m in ((6, 3), (10, 3), (25, 4), (60, 2), (9000, 3))],
  ["1 <= len(numbers) <= 100000"], "O(n)", "O(1)")

E("jump-game-iv", "teleport-tiles", "Teleport Tiles", "graphs", "breadth-first-search",
  "You stand on the first tile of a row. In one step you can go to the next tile, to the tile before, or jump to any other tile with the same number. Return the smallest number of steps to the last tile.",
  '''
def f(tiles):
    places = defaultdict(list)
    for i, number in enumerate(tiles):
        places[number].append(i)
    seen = {0}
    level, steps = [0], 0
    while True:
        after = []
        for i in level:
            if i == len(tiles) - 1:
                return steps
            for j in (i - 1, i + 1, *places[tiles[i]]):
                if 0 <= j < len(tiles) and j not in seen:
                    seen.add(j)
                    after.append(j)
            # Everybody with this number is reached now. Never look at the list again.
            places[tiles[i]].clear()
        level = after
        steps += 1''', '''
def f(tiles):
    n = len(tiles)
    best = [0] + [inf] * (n - 1)
    changed = True
    while changed:
        changed = False
        for i in range(n):
            for j in range(n):
                if (abs(i - j) == 1 or tiles[i] == tiles[j]) and best[i] + 1 < best[j]:
                    best[j] = best[i] + 1
                    changed = True
    return best[-1]''',
  [(("(i - 1, i + 1, *places[tiles[i]])", "(i + 1, *places[tiles[i]])"), "misread"), (("            places[tiles[i]].clear()\n", ""), "too_slow")],
  ["Which search finds the smallest number of steps?", "Breadth first: all tiles with 1 step, then all with 2, and so on.", "Store the places of each number. From a tile go to both neighbours and to all tiles with the same number. Empty this list afterwards, otherwise many equal tiles make it very slow."],
  [[[4, 9, 2, 4, 7, 9, 5]], [[6]]], ["Go to the first 9, jump to the other 9, then go to 5.", "You are already there."],
  lambda: [[[1, 1]], [[1, 2]], [[7, 6, 9, 6, 9, 6, 9, 7]], [[7, 1, 2, 3, 9, 7, 8, 6, 5, 9]], [[1, 2, 3, 4, 5]], [[3, 8, 1, 3, 8]], [[6, 1, 9, 2, 8, 9, 2]]] + [[ints(n, 1, m)] for n, m in ((8, 4), (14, 8), (30, 20), (70, 50))] + [[[7] * 12000 + [1, 2]]],
  ["1 <= len(tiles) <= 50000"], "O(n)", "O(n)")

def logic(depth):
    if depth == 0 or random.random() < .15: return ["v", r(0, 1)]
    return ["n", r(2, 3), logic(depth - 1), logic(depth - 1)]
def level_order(node):
    out, row = [], [node]
    while row:
        out += [n and n[1] for n in row]
        row = [c for n in row if n for c in (n[2:] if n[0] == "n" else [None, None])]
        if not any(row): break
    return out

E("evaluate-boolean-binary-tree", "decision-tree-vote", "The Family Vote", "trees", "tree-depth-first",
  "A tree describes a decision. A leaf is 0 for no or 1 for yes. Every other node has two children: 2 means OR, at least one side says yes, and 3 means AND, both sides say yes. Return the decision of the root as True or False.",
  '''
def f(root):
    if not root.left:
        return root.val == 1
    left, right = f(root.left), f(root.right)
    return left or right if root.val == 2 else left and right''', '''
def f(root):
    order, stack = [], [root]
    while stack:
        node = stack.pop()
        order.append(node)
        stack += [child for child in (node.left, node.right) if child]
    value = {}
    for node in reversed(order):
        value[id(node)] = node.val if node.val < 2 else (max if node.val == 2 else min)(value[id(node.left)], value[id(node.right)])
    return value[id(root)] == 1''',
  [(("left or right if root.val == 2 else left and right", "left and right if root.val == 2 else left or right"), "misread"), (("root.val == 1", "True"), "wrong_return")],
  ["What do you need before you can decide at a node?", "The decisions of both children.", "A leaf answers directly. For other nodes ask both sides first and combine the answers with or for 2 and with and for 3."],
  [[[3, 2, 1, 0, 1]], [[2, 0, 0]]], ["0 or 1 is yes, and yes and 1 is yes.", "Both say no."],
  lambda: [[[0]], [[1]], [[2, 0, 1]], [[3, 0, 1]], [[3, 1, 1]], [[2, 1, 3, None, None, 0, 1]]] + [[level_order(logic(d))] for d in (2, 3, 3, 4, 5, 7)],
  ["1 <= number of nodes <= 1000"], "O(n)", "O(height)", kinds=T)

# ---------------------------------------------------------------- 11
E("shuffle-the-array", "zip-two-queues", "Two Queues Become One", "arrays", "one-pass",
  "The list `people` has 2 * `n` entries. The first n stand in the left queue, the last n in the right queue. Let them enter one by one: first from the left, then from the right, then from the left again, and so on. Return the order in which they enter.",
  '''
def f(people, n):
    order = []
    for left, right in zip(people[:n], people[n:]):
        order += [left, right]
    return order''', '''
def f(people, n):
    return [people[i // 2 + (n if i % 2 else 0)] for i in range(2 * n)]''',
  [(("[left, right]", "[right, left]"), "wrong_order"), '''
def f(people, n):
    return people[::2] + people[1::2]'''],
  ["Which two people belong together?", "Number i of the left queue and number i of the right queue.", "Cut the list in the middle. Walk through both halves at the same time and add one person from each."],
  [[[3, 8, 1, 6, 4, 9], 3], [[5, 2], 1]], ["3 with 6, 8 with 4, 1 with 9.", "One from each side."],
  lambda: [[[1, 1], 1], [[1, 2, 3, 4], 2], [[4, 3, 2, 1], 2]] + [[ints(2 * n, 1, 99), n] for n in (3, 4, 5, 7, 10, 25, 500)],
  ["1 <= n <= 500"], "O(n)", "O(n)")

E("array-partition", "weakest-link-teams", "Teams of Two", "greedy", "sort-then-pick",
  "An even number of players has the strengths `strengths`. Put them into teams of two. A team is only as strong as its weaker player. Return the largest possible sum of the strengths of all teams.",
  '''
def f(strengths):
    # Neighbours in sorted order lose the least.
    return sum(sorted(strengths)[::2])''', '''
def f(strengths):
    @cache
    def best(left):
        if not left:
            return 0
        first, rest = left[0], left[1:]
        return max(min(first, rest[i]) + best(rest[:i] + rest[i + 1:]) for i in range(len(rest)))
    if len(strengths) <= 10:
        return best(tuple(sorted(strengths)))
    count, total, odd = Counter(strengths), 0, False
    for value in range(min(count), max(count) + 1):
        for _ in range(count[value]):
            odd = not odd
            total += value if odd else 0
    return total''',
  [(("sorted(strengths)[::2]", "sorted(strengths)[1::2]"), "off_by_one"), (("sorted(strengths)[::2]", "sorted(strengths)[:len(strengths) // 2]"), "misread")],
  ["The strongest player is always lost. Who should be in their team?", "The second strongest, because then the least is lost.", "Sort the strengths and put neighbours together. The weaker one of each pair stands at the places 0, 2, 4 and so on. Add them up."],
  [[[7, 2, 5, 3]], [[4, 4]]], ["2 with 3 and 5 with 7 give 2 + 5.", "One team."],
  lambda: [[[1, 2]], [[-1, 5]], [[1, 1, 9, 9]], [[1, 9, 1, 9]], [[-4, -3, -2, -1]]] + [[ints(n, -20, 20)] for n in (4, 6, 8, 10, 30, 90)] + [[ints(9000, -10**4, 10**4)]],
  ["2 <= len(strengths) <= 20000, an even number", "-10000 <= strengths[i] <= 10000"], "O(n log n)", "O(n)")

E("matrix-diagonal-sum", "crossed-ribbons", "The Crossed Ribbons", "arrays", "matrix-walk",
  "A square gift is a grid of points. Two ribbons cross it from corner to corner. Return the sum of all points under the ribbons. A field in the middle that lies under both ribbons counts only once.",
  '''
def f(gift):
    n = len(gift)
    total = sum(gift[i][i] + gift[i][n - 1 - i] for i in range(n))
    # With an odd size, the middle was added twice.
    if n % 2:
        total -= gift[n // 2][n // 2]
    return total''', '''
def f(gift):
    n = len(gift)
    return sum(gift[i][j] for i in range(n) for j in range(n) if i == j or i + j == n - 1)''',
  [(("    if n % 2:\n        total -= gift[n // 2][n // 2]\n", ""), "misread"), (("n - 1 - i", "-i"), "off_by_one")],
  ["Which places in row i lie under the ribbons?", "Column i and column n - 1 - i.", "Add both places of every row. If the size is odd, the two places are the same in the middle row, so take it away once."],
  [[[[4, 1, 7], [2, 5, 3], [6, 8, 9]]], [[[1, 2], [3, 4]]]], ["4 + 5 + 9 + 7 + 6 = 31.", "Every field is under a ribbon."],
  lambda: [[[[8]]], [[[0, 0], [0, 1]]], [[[1] * 3] * 3], [[[1] * 4] * 4]] + [[grid(n, n, 1, 100)] for n in (3, 4, 5, 7, 12, 25, 60)],
  ["1 <= size <= 100", "1 <= points <= 100"], "O(n)", "O(1)")

E("perfect-number", "number-loves-divisors", "The Perfect Number", "others", "number-theory",
  "A number is perfect if it is the sum of all its positive divisors except itself. Return True if `n` is perfect, otherwise False.",
  '''
def f(n):
    if n == 1:
        return False
    total = 1
    d = 2
    while d * d <= n:
        if n % d == 0:
            total += d
            # The partner of d is a divisor too, but do not count a square root twice.
            if d * d != n:
                total += n // d
        d += 1
    return total == n''', '''
def f(n):
    return n in (6, 28, 496, 8128, 33550336)''',
  [(("    if n == 1:\n        return False\n", ""), "missed_empty"), (("total = 1", "total = 0"), "wrong_start")],
  ["Do you have to try every number up to n?", "Divisors come in pairs, d and n // d. One of them is at most the square root.", "Start with the divisor 1. Try d from 2 up to the square root. If it divides n, add d and its partner. Compare the sum with n. The number 1 is a special case."],
  [[496], [18]], ["1 + 2 + 4 + 8 + 16 + 31 + 62 + 124 + 248 = 496.", "1 + 2 + 3 + 6 + 9 = 21."],
  lambda: [[1], [2], [6], [12], [27], [28], [36], [8128], [33550336], [99999989], [100000000]],
  ["1 <= n <= 100000000"], "O(square root of n)", "O(1)")

E("delete-operation-for-two-strings", "erase-to-same-word", "Erase until They Match", "dynamic-programming", "two-text-dp",
  "Two words stand on a board. In one step you erase one letter from either word. Return the smallest number of steps until both words are equal. Two empty words are equal.",
  '''
def f(a, b):
    # row[j] is the number of steps for the part of a so far and the first j letters of b.
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            if x == y:
                new.append(row[j - 1])
            else:
                new.append(1 + min(row[j], new[j - 1]))
        row = new
    return row[-1]''', '''
def f(a, b):
    @cache
    def common(i, j):
        if i == len(a) or j == len(b):
            return 0
        if a[i] == b[j]:
            return 1 + common(i + 1, j + 1)
        return max(common(i + 1, j), common(i, j + 1))
    return len(a) + len(b) - 2 * common(0, 0)''',
  [(("1 + min(row[j], new[j - 1])", "1 + min(row[j], new[j - 1], row[j - 1])"), "misread"), (("new = [i]", "new = [0]"), "wrong_start")],
  ["Which letters stay?", "A row of letters that appears in both words in the same order, as long as possible.", "Compare the first letters step by step in a table. If two letters are equal, nothing is erased. Otherwise erase one of them and take the cheaper choice."],
  [["plant", "plane"], ["ab", "cd"]], ["Erase t and e.", "All four letters go."],
  lambda: [["a", "a"], ["a", "b"], ["abc", "b"], ["aaa", "a"], ["ab", "ba"]] + [[word(n, "abc"), word(m, "abc")] for n, m in ((5, 4), (8, 9), (14, 12), (30, 25), (90, 80), (450, 400))],
  ["1 <= len(a), len(b) <= 500"], "O(n * m)", "O(m)")

E("find-the-winner-of-the-circular-game", "counting-out-rhyme", "The Counting-Out Rhyme", "others", "simulation",
  "`n` children stand in a circle with the numbers 1 to n. Starting with child 1, they count `k` children, the first one included. The k-th child leaves the circle. Counting goes on with the child after them. This repeats until one child is left. Return the number of this child.",
  '''
def f(n, k):
    # In a circle of 1 the winner stands at place 0.
    winner = 0
    for size in range(2, n + 1):
        winner = (winner + k) % size
    return winner + 1''', '''
def f(n, k):
    circle = deque(range(1, n + 1))
    while len(circle) > 1:
        circle.rotate(-(k - 1))
        circle.popleft()
    return circle[0]''',
  [(("return winner + 1", "return winner"), "off_by_one"), (("range(2, n + 1)", "range(2, n)"), "off_by_one")],
  ["Can you simply play the game with a queue?", "Yes: move k - 1 children to the back, then remove the one in front.", "The queue is easy to write. The short way goes backwards: if you know the place of the winner in a circle of size - 1, then in a circle of size it is k places further, counted round."],
  [[7, 3], [4, 1]], ["3, 6, 2, 7, 5 and 1 leave in this order.", "1, 2 and 3 leave."],
  lambda: [[1, 1], [2, 1], [2, 2], [5, 2], [6, 5], [10, 10], [13, 4], [40, 7], [100, 99], [500, 3], [500, 500]],
  ["1 <= k <= n <= 500"], "O(n)", "O(1)")

E("number-of-longest-increasing-subsequence", "count-best-staircases", "How Many Longest Climbs?", "dynamic-programming", "linear-dp",
  "Choose numbers from `heights` from left to right, with gaps allowed, so that each is larger than the one before. Find the length of the longest such choice. Return how many choices have this length. Choices with different places count as different.",
  '''
def f(heights):
    length = [1] * len(heights)
    ways = [1] * len(heights)
    for i, height in enumerate(heights):
        for j in range(i):
            if heights[j] < height:
                if length[j] + 1 > length[i]:
                    length[i], ways[i] = length[j] + 1, ways[j]
                elif length[j] + 1 == length[i]:
                    ways[i] += ways[j]
    longest = max(length)
    return sum(w for size, w in zip(length, ways) if size == longest)''', '''
def f(heights):
    # total[(last, size)] counts the choices with this last value and size.
    total = Counter()
    for height in heights:
        new = Counter({(height, 1): 1})
        for (last, size), n in total.items():
            if last < height:
                new[height, size + 1] += n
        total += new
    longest = max(size for _, size in total)
    return sum(n for (_, size), n in total.items() if size == longest)''',
  [(("ways[i] += ways[j]", "ways[i] += 1"), "misread"), (("sum(w for size, w in zip(length, ways) if size == longest)", "ways[length.index(longest)]"), "misread")],
  ["Finding the length is a known question. What else must you store for each place?", "The number of longest choices that end there.", "For each place, look at all smaller values before it. If one gives a longer choice, take over its length and its count. If it gives the same length, add its count. At the end add the counts of all places with the longest length."],
  [[[2, 6, 4, 5, 9, 8]], [[3, 3, 3]]], ["2 4 5 9 and 2 4 5 8.", "Each single 3 is a choice."],
  lambda: [[[1]], [[1, 2]], [[2, 1]], [[1, 2, 3, 1, 2, 3]], [[1, 3, 5, 4, 7]]] + [[ints(n, 1, m)] for n, m in ((6, 5), (9, 8), (14, 9), (40, 30), (90, 60), (900, 5000))],
  ["1 <= len(heights) <= 2000"], "O(n * n)", "O(n)")

def scrambled(n):
    def mix(s):
        if len(s) < 2: return s
        i = r(1, len(s) - 1)
        a, b = mix(s[:i]), mix(s[i:])
        return b + a if r(0, 1) else a + b
    a = word(n, "abc")
    return [a, mix(a)]

E("scramble-string", "cut-and-swap-tape", "Cut and Swap the Tape", "dynamic-programming", "interval-dp",
  "Take a tape with the text `a`. Cut it into two parts that are not empty and swap them, or leave them in place. Then do the same with each part on its own, again and again, until every part is a single letter. Return True if the tape can show the text `b` at the end. Both texts have the same length.",
  '''
def f(a, b):
    @cache
    def possible(x, y):
        if x == y:
            return True
        # Different letters can never match, so stop early.
        if sorted(x) != sorted(y):
            return False
        for i in range(1, len(x)):
            if possible(x[:i], y[:i]) and possible(x[i:], y[i:]):
                return True
            if possible(x[:i], y[-i:]) and possible(x[i:], y[:-i]):
                return True
        return False
    return possible(a, b)''', '''
def f(a, b):
    n = len(a)
    ok = [[[a[i] == b[j] for j in range(n)] for i in range(n)]]
    for size in range(2, n + 1):
        ok.append([[any(ok[k - 1][i][j] and ok[size - k - 1][i + k][j + k] or ok[k - 1][i][j + size - k] and ok[size - k - 1][i + k][j] for k in range(1, size)) for j in range(n - size + 1)] for i in range(n - size + 1)])
    return ok[n - 1][0][0]''',
  [(("            if possible(x[:i], y[-i:]) and possible(x[i:], y[:-i]):\n                return True\n", ""), "misread"), '''
def f(a, b):
    return sorted(a) == sorted(b)'''],
  ["Look at the first cut. Which two cases are there?", "Either the parts stay in place or they are swapped.", "Try every place for the first cut. Without a swap, the start of a must become the start of b. With a swap, it must become the end of b. Ask the same question for both parts and remember the answers."],
  [["stone", "nesto"], ["abcd", "bdac"]], ["Cut it into sto and ne, and swap them.", "No first cut gives two parts that fit."],
  lambda: [["a", "a"], ["a", "b"], ["ab", "ba"], ["abc", "bca"], ["abcde", "caebd"], ["aabb", "abab"]] + [scrambled(n) for n in (5, 8, 12, 20, 30)] + [(lambda a: [a, "".join(random.sample(a, len(a)))])(word(n, "abcdefgh")) for n in (6, 8, 10)],
  ["1 <= len(a) == len(b) <= 30"], "O(n to the power of 4)", "O(n to the power of 3)")

E("maximum-length-of-a-concatenated-string-with-unique-characters", "no-letter-twice-banner", "The Banner without Repeats", "backtracking", "choose-or-skip",
  "Choose some of the words in `parts` and hang them side by side as a banner. No letter may appear twice on the banner. Return the largest number of letters it can have. A word that repeats a letter itself can never be used.",
  '''
def f(parts):
    def longest(i, used):
        if i == len(parts):
            return len(used)
        best = longest(i + 1, used)
        letters = set(parts[i])
        # Use the word only if all its letters are new and different.
        if len(letters) == len(parts[i]) and not letters & used:
            best = max(best, longest(i + 1, used | letters))
        return best
    return longest(0, set())''', '''
def f(parts):
    banners = {""}
    for part in parts:
        banners |= {b + part for b in banners if len(set(b + part)) == len(b + part)}
    return max(map(len, banners))''',
  [(("len(letters) == len(parts[i]) and ", ""), "missed_empty"), '''
def f(parts):
    used = set()
    for part in parts:
        if len(set(part)) == len(part) and not used & set(part):
            used |= set(part)
    return len(used)'''],
  ["Which choice do you have for each word?", "Take it or skip it.", "Go through the words and carry the set of letters on the banner. Skipping is always possible. Taking is possible if the word has no repeated letter and shares none with the banner. Return the larger result."],
  [[["sun", "at", "nail", "tub"]], [["pop"]]], ["nail and tub share no letter. No other choice has 7 letters.", "The word repeats its own p."],
  lambda: [[["a"]], [["ab", "bc", "ca"]], [["ab", "cd", "abcd"]], [["aa", "bb"]], [["un", "iq", "ue"]]] + [[words(n, 4, "abcdefghijkl")] for n in (3, 5, 7, 9, 12)],
  ["1 <= len(parts) <= 16", "1 <= len(parts[i]) <= 26"], "O(2 to the power of n)", "O(n)")

E("add-one-row-to-tree", "new-floor-in-tree", "A New Floor in the Tree House", "trees", "tree-level-order",
  "Put a new row of nodes with the number `value` into a binary tree, at the level `depth`. The root is level 1. Every node on level depth - 1 gets two new children: its old left side then hangs on the left of the new left child, and its old right side on the right of the new right child. If depth is 1, the new node becomes the root and the old tree its left side. Return the root.",
  '''
def f(root, value, depth):
    if depth == 1:
        return TreeNode(value, root)
    level = [root]
    for _ in range(depth - 2):
        level = [child for node in level for child in (node.left, node.right) if child]
    for node in level:
        node.left = TreeNode(value, node.left)
        # The old right side stays on the right.
        node.right = TreeNode(value, None, node.right)
    return root''', '''
def f(root, value, depth):
    def add(node, level, left):
        if level == depth:
            return TreeNode(value, node, None) if left else TreeNode(value, None, node)
        if node:
            node.left = add(node.left, level + 1, True)
            node.right = add(node.right, level + 1, False)
        return node
    def guard(node, level, left):
        if not node:
            return None
        if level == depth - 1:
            node.left, node.right = TreeNode(value, node.left), TreeNode(value, None, node.right)
            return node
        node.left, node.right = guard(node.left, level + 1, True), guard(node.right, level + 1, False)
        return node
    return add(root, 1, True) if depth == 1 else guard(root, 1, True)''',
  [(("TreeNode(value, None, node.right)", "TreeNode(value, node.right)"), "misread"), (("range(depth - 2)", "range(depth - 1)"), "off_by_one")],
  ["Which nodes have to change?", "Only the nodes on the level above the new row.", "Handle depth 1 on its own. Otherwise walk down level by level to depth - 1. Give each node there two new children that take over its old sides."],
  [[[5, 3, 8, 1], 7, 2], [[4, 6], 9, 1]], ["Both new nodes hang under 5. 3 is on the left of the first, 8 on the right of the second.", "9 is the new root."],
  lambda: [[[1], 2, 1], [[1], 2, 2], [[1, 2], 5, 3], [[1, None, 2], 5, 2], [[1, 2, 3, 4], 5, 3], [[1, 2, 3, 4], 5, 4]] + [[tree(n), 7, d] for n, d in ((5, 2), (8, 3), (15, 3), (40, 4), (300, 5))],
  ["1 <= number of nodes <= 1000", "1 <= depth <= height + 1"], "O(n)", "O(n)", kinds=["tree", None, None], nodes_out=True)

E("non-decreasing-array", "one-repair-allowed", "One Repair Is Allowed", "greedy", "sort-then-pick",
  "A path should never go down: each height must be at least as large as the one before. You may change at most one height to any number. Return True if that is enough, otherwise False.",
  '''
def f(heights):
    heights = heights[:]
    repaired = False
    for i in range(1, len(heights)):
        if heights[i] < heights[i - 1]:
            if repaired:
                return False
            repaired = True
            # Lower the left one if possible, otherwise raise the right one.
            if i >= 2 and heights[i - 2] > heights[i]:
                heights[i] = heights[i - 1]
    return True''', '''
def f(heights):
    def fine(row):
        return all(a <= b for a, b in zip(row, row[1:]))
    return len(heights) < 2 or any(fine(heights[:i] + heights[i + 1:]) for i in range(len(heights)))''',
  ['''
def f(heights):
    return sum(b < a for a, b in zip(heights, heights[1:])) <= 1''', (("i >= 2 and heights[i - 2] > heights[i]", "True"), "misread")],
  ["At a fall you can lower the left height or raise the right one. Which is better?", "Lowering the left one is better, because it does not hurt later. When is it not possible?", "Walk and look for falls. At the second fall, return False. At the first one, lower the left height if the one before it allows this. Otherwise raise the right one to the left one."],
  [[[3, 5, 4, 6]], [[4, 7, 2, 3]]], ["Change 5 to 4.", "4 and 7 are both larger than 2 and 3."],
  lambda: [[[1]], [[2, 1]], [[3, 2, 1]], [[5, 7, 1, 8]], [[1, 5, 3, 4, 2]], [[3, 4, 2, 3]], [[1, 1, 1]]] + [[(lambda a, i, v: a[:i] + [v] + a[i + 1:])(sorted(ints(n, 0, 60)), r(0, n - 1), r(0, 60))] for n in (4, 6, 10, 30, 80)] + [[ints(5, 0, 9)], [list(range(9000)) + [5]]],
  ["1 <= len(heights) <= 10000"], "O(n)", "O(n)")

E("partition-array-for-maximum-sum", "group-photo-hats", "Everybody Gets the Best Hat", "dynamic-programming", "linear-dp",
  "Cut the list into pieces of at most `k` neighbours each. In every piece, all numbers become the largest number of the piece. Return the largest possible sum of the whole list afterwards.",
  '''
def f(numbers, k):
    # best[i] is the largest sum for the first i numbers.
    best = [0] * (len(numbers) + 1)
    for end in range(1, len(numbers) + 1):
        largest = 0
        for size in range(1, min(k, end) + 1):
            largest = max(largest, numbers[end - size])
            best[end] = max(best[end], best[end - size] + largest * size)
    return best[-1]''', '''
def f(numbers, k):
    @cache
    def go(i):
        if i == len(numbers):
            return 0
        return max(max(numbers[i:j]) * (j - i) + go(j) for j in range(i + 1, min(i + k, len(numbers)) + 1))
    return go(0)''',
  [(("min(k, end) + 1", "min(k, end)"), "off_by_one"), '''
def f(numbers, k):
    return sum(max(numbers[i:i + k]) * len(numbers[i:i + k]) for i in range(0, len(numbers), k))'''],
  ["Which sizes can the last piece have?", "1 to k. Before it lies the same problem with fewer numbers.", "For every end, try all sizes of the last piece. Carry its largest number while the piece grows to the left. The value is the best sum before the piece plus size times the largest number."],
  [[[2, 8, 3, 6, 1], 2], [[4, 9], 1]], ["The pieces 2 8, 3 and 6 1 give 16 + 3 + 12.", "Nothing changes: 13."],
  lambda: [[[5], 1], [[1, 1, 1], 3], [[1, 9, 1], 3], [[9, 1, 1, 9], 2], [[0, 0, 5], 2]] + [[ints(n, 0, 30), k] for n, k in ((5, 2), (8, 3), (12, 4), (30, 5), (90, 10), (450, 40))],
  ["1 <= k <= len(numbers) <= 500", "0 <= numbers[i] <= 1000000000"], "O(n * k)", "O(n)")

E("concatenated-words", "words-made-of-words", "Words Made of Words", "dynamic-programming", "linear-dp",
  "All words in `words` are different. Return every word that can be put together from at least two shorter words of the same list. A word may be used several times. The order of the answer does not matter.",
  '''
def f(words):
    known = set()
    found = []
    def fits(text):
        # possible[i] says if the first i letters can be put together.
        possible = [True] + [False] * len(text)
        for end in range(1, len(text) + 1):
            possible[end] = any(possible[start] and text[start:end] in known for start in range(end))
        return possible[-1]
    # Short words first, so known holds only words that can be a part.
    for text in sorted(words, key=len):
        if fits(text):
            found.append(text)
        known.add(text)
    return found''', '''
def f(words):
    pool = set(words)
    @cache
    def parts(text):
        most = 1 if text in pool else -inf
        for i in range(1, len(text)):
            if text[:i] in pool:
                most = max(most, 1 + parts(text[i:]))
        return most
    return [text for text in words if parts(text) >= 2]''',
  [(("sorted(words, key=len)", "words"), "wrong_order"), '''
def f(words):
    pool = set(words)
    return [w for w in words if any(w[:i] in pool and w[i:] in pool for i in range(1, len(w)))]'''],
  ["How do you check one word?", "For each end: is there a place before it that can be reached, and is the rest a word?", "Sort by length. For every word, test with a list of reachable places whether it splits into words that are already known, which are all shorter or equally long. Then add the word itself to the known ones."],
  [[["rain", "bow", "rainbow", "ow", "b", "rainb"]], [["a", "bc"]]], ["bow is b + ow, rainbow is rain + bow, rainb is rain + b.", "Nothing can be put together."],
  lambda: [[["a"]], [["a", "aa", "aaa"]], [["ab", "abab", "ababa"]], [["cat", "dog", "catdogcat"]]] + [[sorted({word(r(1, 5), "ab") for _ in range(n)}, key=lambda _: random.random())] for n in (5, 9, 15, 40)] + [[sorted({word(r(1, 7), "abc") for _ in range(120)})], [["a" * i for i in range(1, 60)]]],
  ["1 <= len(words) <= 10000", "1 <= len(words[i]) <= 60"], "O(total length * longest word)", "O(total length)", compare="return_unordered")

E("count-subarrays-where-max-element-appears-at-least-k-times", "loudest-note-pieces", "Pieces with the Loudest Note", "sliding-window", "stretching-window",
  "Find the largest number in the list. Return how many pieces of the list without gaps contain this number at least `k` times.",
  '''
def f(notes, k):
    loudest = max(notes)
    pieces = count = start = 0
    for note in notes:
        count += note == loudest
        while count >= k:
            count -= notes[start] == loudest
            start += 1
        # Every start before this place gives a piece with enough of them.
        pieces += start
    return pieces''', '''
def f(notes, k):
    top = max(notes)
    return sum(notes[i:j].count(top) >= k for i in range(len(notes)) for j in range(i + 1, len(notes) + 1))''',
  [(("pieces += start", "pieces += 1 if start else 0"), "misread"), (("while count >= k", "while count > k"), "off_by_one")],
  ["Fix the end of a piece. Which starts are good?", "All starts up to some place, and this place only moves to the right.", "Add each new note. While the window has k loudest notes, move the start on. After that, exactly the starts before it are good for this end, so add their number."],
  [[[6, 2, 6, 1], 2], [[3, 9], 2]], ["6 2 6 and 6 2 6 1.", "9 appears only once."],
  lambda: [[[1], 1], [[1, 1], 1], [[1, 1, 1], 2], [[1, 4, 2, 1], 3], [[2, 2, 1, 2], 2]] + [[ints(n, 1, m), k] for n, m, k in ((6, 3, 1), (10, 3, 2), (20, 4, 3), (60, 3, 4), (9000, 5, 40))],
  ["1 <= len(notes) <= 100000", "1 <= k <= 100000"], "O(n)", "O(1)")

E("number-of-sub-arrays-of-size-k-and-average-greater-than-or-equal-to-threshold", "good-week-count", "Count the Good Weeks", "sliding-window", "fixed-window",
  "`sales` holds the sales of each day. Look at all groups of `k` days in a row. Return how many of them have an average of at least `goal`.",
  '''
def f(sales, k, goal):
    # Compare sums, so that no division is needed.
    need = k * goal
    total = sum(sales[:k])
    good = int(total >= need)
    for i in range(k, len(sales)):
        total += sales[i] - sales[i - k]
        good += total >= need
    return good''', '''
def f(sales, k, goal):
    return sum(sum(sales[i:i + k]) / k >= goal for i in range(len(sales) - k + 1))''',
  [(("good = int(total >= need)", "good = 0"), "wrong_start"), (("total >= need\n    return", "total > need\n    return"), "off_by_one")],
  ["What changes in the sum when the group moves on by one day?", "One day comes in and one goes out.", "Work out the sum of the first k days. Then slide: add the new day and take off the oldest. Compare the sum with k * goal."],
  [[[4, 6, 5, 9, 1], 3, 5], [[2, 2], 2, 3]], ["The sums are 15, 20 and 15, and all reach 15.", "4 is less than 6."],
  lambda: [[[5], 1, 5], [[5], 1, 6], [[1, 1, 1], 1, 0], [[1, 9, 1, 9], 2, 5]] + [[ints(n, 0, 20), k, g] for n, k, g in ((5, 2, 10), (9, 3, 9), (20, 4, 10), (60, 7, 10), (12000, 300, 10))],
  ["1 <= k <= len(sales) <= 100000", "0 <= sales[i], goal <= 10000"], "O(n)", "O(1)")

E("next-greater-node-in-linked-list", "taller-in-the-queue", "The Next Taller Person", "stack", "monotonic-stack",
  "People stand in a queue, given as a linked list of their heights. For each person, find the first person behind them who is taller. Return a list with these heights, and 0 where nobody taller follows.",
  '''
def f(head):
    answer = []
    # The stack holds the places and heights that still wait for a taller person.
    waiting = []
    place = 0
    while head:
        answer.append(0)
        while waiting and waiting[-1][1] < head.val:
            answer[waiting.pop()[0]] = head.val
        waiting.append((place, head.val))
        place += 1
        head = head.next
    return answer''', '''
def f(head):
    answer = []
    while head:
        other = head.next
        while other and other.val <= head.val:
            other = other.next
        answer.append(other.val if other else 0)
        head = head.next
    return answer''',
  [(("while waiting and", "if waiting and"), "wrong_loop"), (("waiting[-1][1] < head.val", "waiting[-1][1] <= head.val"), "off_by_one")],
  ["When a tall person comes, for whom is this the answer?", "For all smaller ones who still wait. The last one waits on top of a stack.", "Walk through the list and keep a stack of places without an answer. A new height answers all smaller ones on the top. Then it waits itself. Those left at the end keep 0."],
  [[[5, 3, 8, 6, 7]], [[4, 4]]], ["8 is the answer for 5 and 3, and 7 for 6.", "Equal is not taller."],
  lambda: [[[1]], [[1, 2]], [[2, 1]], [[1, 2, 3]], [[3, 2, 1, 4]]] + [[ints(n, 1, 20)] for n in (4, 8, 15, 40, 90)] + [[list(range(7000, 0, -1)) + [9000]]],
  ["1 <= number of people <= 10000", "1 <= height <= 1000000000"], "O(n)", "O(n)", kinds=["list"])

E("adding-spaces-to-a-string", "put-the-spaces-back", "Put the Spaces Back", "two-pointers", "same-direction",
  "A text lost its spaces. `places` holds, in rising order, the indexes in `text` before which a space belongs. The indexes are those of the original text without spaces. Return the text with the spaces.",
  '''
def f(text, places):
    parts = []
    start = 0
    for place in places:
        parts.append(text[start:place])
        start = place
    # The rest behind the last space.
    parts.append(text[start:])
    return " ".join(parts)''', '''
def f(text, places):
    marks = set(places)
    return "".join(" " + c if i in marks else c for i, c in enumerate(text))''',
  [(("    parts.append(text[start:])\n", ""), "missed_empty"), '''
def f(text, places):
    for place in places:
        text = text[:place] + " " + text[place:]
    return text'''],
  ["What happens to the later indexes if you put in the first space?", "They move. So cut the original text instead of changing it.", "Cut the text at the given places into parts and join them with spaces. Do not forget the part behind the last place."],
  [["agoodday", [1, 5]], ["hello", [0]]], ["a, good and day.", "A space at the very start."],
  lambda: [["a", [0]], ["ab", [1]], ["ab", [0, 1]], ["abc", [2]]] + [[word(n, "abcd"), sorted(random.sample(range(n), k))] for n, k in ((5, 2), (9, 3), (15, 6), (40, 10), (90, 80), (9000, 3000))],
  ["1 <= len(text) <= 300000", "1 <= len(places) <= len(text)"], "O(n)", "O(n)")
