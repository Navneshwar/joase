"""The questions that were still missing from LeetCode 75, Top Interview 150 and Grind 75, in our own words.
Some of them ask for a class or for shared nodes on other sites. Here the same idea is a function on plain lists."""
import random
r = random.randint
P = []
def E(id, title, topic, method, level, slug, statement, solution, second, wrong, hints, shown, whys, more, limits, time, space, **k):
    P.append(dict(id=id, title=title, topic=topic, method=method, level=level, leetcode=slug, statement=statement, solution=solution, second=second,
                  wrong=wrong, hints=hints, shown=shown, whys=whys, more=more, limits=limits, time=time, space=space, **k))
def ints(n, a, b): return [r(a, b) for _ in range(n)]
def word(n, letters="abc"): return "".join(random.choice(letters) for _ in range(n))
def grid(h, w, a, b): return [ints(w, a, b) for _ in range(h)]
def bst(values):
    """Level order list of a search tree, filled in the given order."""
    root = None
    def put(t, v):
        if t is None:
            return [v, None, None]
        t[1 if v < t[0] else 2] = put(t[1 if v < t[0] else 2], v)
        return t
    for v in values:
        root = put(root, v)
    return level(root)
def level(root):
    out, row = [], [root]
    while row:
        t = row.pop(0)
        out.append(t and t[0])
        if t:
            row += t[1:]
    while out and out[-1] is None:
        out.pop()
    return out
def anytree(n, a, b):
    root, spots = [r(a, b), None, None], []
    spots += [(root, 1), (root, 2)]
    for _ in range(n - 1):
        t, side = spots.pop(r(0, len(spots) - 1))
        t[side] = [r(a, b), None, None]
        spots += [(t[side], 1), (t[side], 2)]
    return level(root) if n else []

# LeetCode 75
E("extra-marbles", "Extra Marbles", "arrays", "one-pass", "easy", "kids-with-the-greatest-number-of-candies",
  "`marbles[i]` is the number of marbles child i has. You hold `extra` marbles and think about giving all of them to one child. Return a list with True for each child who would then have at least as many marbles as every other child, and False for the others.",
  '''
def extra_marbles(marbles, extra):
    most = max(marbles)
    # Giving marbles to a child does not change what the others have.
    return [count + extra >= most for count in marbles]''', '''
def extra_marbles(marbles, extra):
    return [all(m + extra >= other for other in marbles) for m in marbles]''',
  [((">= most", "> most"), "off_by_one")],
  ["With whom do you compare each child?", "Only the largest number matters.", "Find the largest number once. A child gets True if its own marbles plus the extra ones reach that number."],
  [[[4, 1, 6, 3], 3], [[4, 1], 0]], ["1 + 3 is less than 6.", ""], lambda: [[[7], 0], [[2, 2], 0], [[9, 1, 8], 1]] + [[ints(n, 0, 20), r(0, 9)] for n in (3, 5, 9, 20, 60, 90)] + [[ints(20000, 0, 9999), 500]], ["1 <= len(marbles) <= 20000", "0 <= extra"], "O(n)", "O(n)")

E("balloon-ride", "Balloon Ride", "arrays", "prefix-sum", "easy", "find-the-highest-altitude",
  "A hot air balloon starts at height 0. `changes` lists by how many metres it rises or sinks from one point to the next. Return the greatest height it reaches at any point, the start included.",
  '''
def balloon_ride(changes):
    height = highest = 0
    for change in changes:
        height += change
        highest = max(highest, height)
    return highest''', '''
def balloon_ride(changes):
    return max(sum(changes[:i]) for i in range(len(changes) + 1))''',
  [(("height = highest = 0", "height = 0\n    highest = -inf"), "wrong_start"), (("return highest", "return max(changes, default=0)"), "misread")],
  ["What is the height after the first three changes?", "Keep a running total and the best value of it.", "Add each change to the current height and compare with the greatest one so far. The start counts too, so begin with 0."],
  [[[-3, 2, 6, -1, -8]], [[-4, -3]]], ["The heights are 0, -3, -1, 5, 4, -4.", "It never gets higher than the start."], lambda: [[[]], [[3]], [[-3]], [[0]]] + [[ints(n, -9, 9)] for n in (2, 4, 7, 12, 40, 90)] + [[ints(20000, -100, 100)]], ["0 <= len(changes) <= 20000"], "O(n)", "O(1)")

E("only-in-one-garden", "Only in One Garden", "hashing", "hash-lookup", "easy", "find-the-difference-of-two-arrays",
  "Two neighbours list the plants in their gardens as numbers, and a number can appear more than once. Return two lists: first the plants that only the first garden has, then those that only the second one has. Each plant is listed once, from small to large.",
  '''
def only_in_one_garden(first, second):
    a, b = set(first), set(second)
    return [sorted(a - b), sorted(b - a)]''', '''
def only_in_one_garden(first, second):
    def only(x, y):
        return [v for i, v in enumerate(sorted(x)) if v not in y and v not in sorted(x)[:i]]
    return [only(first, second), only(second, first)]''',
  [('''
def only_in_one_garden(first, second):
    return [sorted(v for v in first if v not in second), sorted(v for v in second if v not in first)]''', "wrong_duplicates")],
  ["How can you ask quickly whether a plant is in the other garden?", "Turn both lists into sets.", "Sets drop repeats and can be subtracted: `a - b` holds what is only in a. Sort both results."],
  [[[4, 7, 9], [7, 2, 8]], [[5, 5], [5]]], ["", "Both have only plant 5."], lambda: [[[], []], [[1, 1], []], [[], [2, 2]]] + [[ints(n, 0, n), ints(m, 0, n)] for n, m in ((3, 4), (6, 6), (12, 9), (30, 30), (80, 60))] + [[[-3, 3], [3]], [ints(9000, 0, 20000), ints(9000, 0, 20000)]], ["0 <= len(first), len(second) <= 9000"], "O(n log n)", "O(n)")

E("retype-the-sign", "Rearrange the Sign", "hashing", "counting", "medium", "determine-if-two-strings-are-close",
  "A shop sign shows the letters `first`. You can change it with two kinds of moves, as often as you like:\n\n- Swap any two letters of the sign.\n- Pick two different letters that are both on the sign, and turn every copy of the one into the other and the other way round.\n\nReturn True if the sign can be made to show `second`.",
  '''
def rearrange_the_sign(first, second):
    a, b = Counter(first), Counter(second)
    # Moves never bring in a new letter. They only pass the counts around.
    return a.keys() == b.keys() and sorted(a.values()) == sorted(b.values())''', '''
def rearrange_the_sign(first, second):
    if set(first) != set(second) or len(first) != len(second):
        return False
    letters = sorted(set(first))
    if len(letters) <= 6:
        return any(all(first.count(x) == second.count(y) for x, y in zip(letters, p)) for p in permutations(letters))
    return sorted(first.count(x) for x in letters) == sorted(second.count(x) for x in letters)''',
  [(("a.keys() == b.keys() and ", ""), "misread"), (("return a.keys() == b.keys() and sorted(a.values()) == sorted(b.values())", "return a == b"), "misread")],
  ["What can the second move do to the counts of the letters?", "The order does not matter at all. Look at which letters there are, and how often.", "Swapping makes every order possible. The second move exchanges the counts of two letters. So both signs need the same set of letters, and the same counts, no matter which letter has which."],
  [['aabccc', 'bbcaaa'], ["ab", "aa"]], ["Counts 1, 2 and 3 in both.", "Every move keeps the two letters different from each other."], lambda: [["a", "a"], ["a", "b"], ["aab", "abb"], ["aabb", "ab"], ["uuv", "vvw"]] + [(lambda w, p: ["".join(p[c] for c in w), "".join(random.sample(w, len(w)))])(word(n, "abcd"), dict(zip("abcd", random.sample("abcd", 4)))) for n in (4, 7, 12, 30, 90)] + [[word(9), word(9)] for _ in range(4)] + [[word(20000, "abcdefgh"), word(20000, "abcdefgh")]], ["1 <= len(first), len(second) <= 20000"], "O(n)", "O(alphabet)")

E("eraser-stars", "Eraser Stars", "stack", "matching-stack", "medium", "removing-stars-from-a-string",
  "While you read a text from left to right, every star `*` erases the nearest letter before it that is still there, and then disappears itself. There is always a letter left to erase. Return what remains of `text`.",
  '''
def eraser_stars(text):
    kept = []
    for c in text:
        if c == "*":
            kept.pop()
        else:
            kept.append(c)
    return "".join(kept)''', '''
def eraser_stars(text):
    while "*" in text:
        i = text.index("*")
        text = text[:i - 1] + text[i + 1:]
    return text''',
  [('''
def eraser_stars(text):
    return re.sub(r"[a-z]\\*", "", text).replace("*", "")''', "misread")],
  ["Two stars follow each other. Which letters disappear?", "The letter written last is erased first.", "Put each letter on a stack. A star takes the top one off. At the end the stack holds the rest in the right order."],
  [['plans*et*'], ["ab**"]], ["", "Nothing remains."], lambda: [[""], ["a"], ["a*"], ["ab*c*"], ["abc***"]] + [[(lambda s, d: "".join(c for c in s))((lambda: [(lambda st: ("*", st.__setitem__(0, st[0] - 1))[0] if st[0] and random.random() < .4 else (word(1, "abcd"), st.__setitem__(0, st[0] + 1))[0])(S) for S in [[0]] for _ in range(n)])(), 0)] for n in (6, 9, 15, 40, 90, 20000)], ["0 <= len(text) <= 20000"], "O(n)", "O(n)")

E("village-vote", "Village Vote", "stack", "matching-stack", "medium", "dota2-senate",
  "People from the villages `A` and `B` sit in a row and speak in turns, from left to right, again and again. Whoever speaks sends one person of the other village home for good. When only people of one village are left, that village has won. Everyone plays as well as possible, which means: always send home the next person of the other village who would speak. Given `row`, return the letter of the village that wins.",
  '''
def village_vote(row):
    size = len(row)
    a = deque(i for i, c in enumerate(row) if c == "A")
    b = deque(i for i, c in enumerate(row) if c == "B")
    while a and b:
        first, second = a.popleft(), b.popleft()
        # The earlier one speaks, sends the other home and waits for the next round.
        if first < second:
            a.append(first + size)
        else:
            b.append(second + size)
    return "A" if a else "B"''', '''
def village_vote(row):
    people = list(row)
    i = 0
    while len(set(people)) > 1:
        me = people[i]
        n = len(people)
        j = next((i + d) % n for d in range(1, n) if people[(i + d) % n] != me)
        people.pop(j)
        if j < i:
            i -= 1
        i = (i + 1) % len(people)
    return people[0]''',
  [('''
def village_vote(row):
    return "A" if row.count("A") > row.count("B") or row.count("A") == row.count("B") and row[0] == "A" else "B"''', "misread"), (("a.append(first + size)", "a.append(first)"), "misread")],
  ["Whom should the first speaker send home: someone who has just spoken or someone who is about to?", "Keep one queue of places for each village.", "Compare the first places in both queues. The smaller one speaks first, removes the other one, and joins the end of its queue with a place one round later. When a queue is empty, the other village has won."],
  [["AB"], ["ABB"]], ["A sends B home.", "A removes the first B, then the second B removes A."], lambda: [["A"], ["B"], ["BA"], ["BBAAA"], ["ABBA"]] + [[word(n, "AB")] for n in (5, 6, 7, 9, 12, 20, 40, 90)] + [["AB" * 5000 + "B"]], ["1 <= len(row) <= 10001"], "O(n)", "O(n)")

E("richest-floor", "Richest Floor", "trees", "tree-level-order", "medium", "maximum-level-sum-of-a-binary-tree",
  "Add up the values of each level of a binary tree. The root is on level 1. Return the number of the level with the largest sum. If several levels share it, return the one nearest to the root. The tree is not empty.",
  '''
def richest_floor(root):
    best, answer = -inf, 0
    row, level = [root], 1
    while row:
        total = sum(node.val for node in row)
        # Only a larger sum wins, so the upper level is kept in a tie.
        if total > best:
            best, answer = total, level
        row = [child for node in row for child in (node.left, node.right) if child]
        level += 1
    return answer''', '''
def richest_floor(root):
    sums = Counter()
    def walk(node, depth):
        if node:
            sums[depth] += node.val
            walk(node.left, depth + 1)
            walk(node.right, depth + 1)
    walk(root, 1)
    return min(sums, key=lambda d: (-sums[d], d))''',
  [(("if total > best:", "if total >= best:"), "wrong_order"), (("best, answer = -inf, 0", "best, answer = 0, 1"), "wrong_start")],
  ["How do you get all nodes of one level together?", "Go through the tree level by level.", "Hold the nodes of one level in a list and add up their values. Then replace the list by all their children. Remember the best sum and its level. Values can be negative, so do not start with 0."],
  [[[2, 3, 5, 1, None, None, 4]], [[-5, -2, -3]]], ["The sums are 2, 8 and 5.", "Both levels give -5, so level 1."], lambda: [[[4]], [[-1]], [[-9, -1]], [[0, 0, 0]]] + [[anytree(n, -9, 9)] for n in (3, 5, 8, 12, 20, 40, 90)] + [[anytree(3000, -99, 99)]], ["The tree has 1 to 3000 nodes"], "O(n)", "O(width)", kinds=["tree"])

E("family-branch", "Family Branch", "trees", "search-tree-order", "easy", "search-in-a-binary-search-tree",
  "In a search tree everything on the left of a node is smaller and everything on the right is larger. Find the node with the value `wanted` and return it together with everything below it. Return an empty tree if there is no such node.",
  '''
def family_branch(root, wanted):
    while root and root.val != wanted:
        # The order tells you which side to drop.
        root = root.left if wanted < root.val else root.right
    return root''', '''
def family_branch(root, wanted):
    todo = [root]
    while todo:
        node = todo.pop()
        if node:
            if node.val == wanted:
                return node
            todo += [node.left, node.right]
    return None''',
  [(("root.left if wanted < root.val else root.right", "root.right if wanted < root.val else root.left"), "misread"), ('''
def family_branch(root, wanted):
    while root.val != wanted:
        root = root.left if wanted < root.val else root.right
    return root''', "missed_empty")],
  ["The root is 8 and you look for 5. Which half can you forget?", "Compare and go to one side only.", "While there is a node and it is not the wanted one, go left if the wanted value is smaller, otherwise right. What you hold at the end is the answer, also if it is nothing."],
  [[[8, 3, 10, 1, 6], 3], [[4, 2, 7], 5]], ["", "5 is not in the tree."], lambda: [[[], 1], [[1], 1], [[1], 2]] + [(lambda v: [bst(v), random.choice(v) if r(0, 2) else r(0, 99)])(random.sample(range(100), n)) for n in (3, 5, 9, 15, 30, 60)] + [(lambda v: [bst(v), v[1500]])(random.sample(range(9999), 3000))], ["The tree has 0 to 3000 nodes", "All values are different"], "O(height)", "O(1)", kinds=["tree", None], nodes_out=True)

E("fire-drill", "Fire Drill", "graphs", "breadth-first-search", "medium", "nearest-exit-from-entrance-in-maze",
  "A building is a grid of texts: `.` is a free field and `+` is a wall. You stand on the free field `[row, column]` given as `start`. In one step you move up, down, left or right to a free field. Every free field at the edge of the grid is an exit, but the field you start on does not count as one. Return the smallest number of steps to an exit, or -1 if you cannot get out.",
  '''
def fire_drill(plan, start):
    height, width = len(plan), len(plan[0])
    seen = {tuple(start)}
    queue = deque([(start[0], start[1], 0)])
    while queue:
        y, x, steps = queue.popleft()
        if steps and (y in (0, height - 1) or x in (0, width - 1)):
            return steps
        for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= a < height and 0 <= b < width and plan[a][b] == "." and (a, b) not in seen:
                # Mark it now, or it joins the queue several times.
                seen.add((a, b))
                queue.append((a, b, steps + 1))
    return -1''', '''
def fire_drill(plan, start):
    h, w = len(plan), len(plan[0])
    reach, steps = {tuple(start)}, 0
    while True:
        out = [(y, x) for y, x in reach if (y in (0, h - 1) or x in (0, w - 1)) and [y, x] != start]
        if out:
            return steps
        more = reach | {(y + a, x + b) for y, x in reach for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= y + a < h and 0 <= x + b < w and plan[y + a][x + b] == "."}
        if more == reach:
            return -1
        reach, steps = more, steps + 1''',
  [(("if steps and (y in", "if (y in"), "misread"), (("queue.popleft()", "queue.pop()"), "wrong_structure")],
  ["Which search finds the fewest steps?", "Spread out from the start like a wave.", "Put the start in a queue with 0 steps. Take out the first field. If it is at the edge and not the start, its steps are the answer. Otherwise add all free neighbours you have not seen."],
  [[['+.++', '+...', '+++.'], [1, 1]], [[".+", "++"], [0, 0]]], ["One step up is an exit.", "The start does not count."], lambda: [[["."], [0, 0]], [[".."], [0, 1]], [["+++", "+.+", "+++"], [1, 1]], [["+++", "+.+", "+.+"], [1, 1]]] + [(lambda g: [["".join(row) for row in g], [y0, x0]] if not g[y0].__setitem__(x0, ".") else 0)([[random.choice("..+") for _ in range(w)] for _ in range(h)]) for h, w, y0, x0 in ((3, 4, 1, 1), (4, 4, 2, 2), (5, 6, 2, 3), (6, 6, 3, 2), (7, 9, 3, 4), (9, 9, 4, 4), (12, 12, 5, 6))] + [[["+" * 120] + ["+" + "." * 118 + "+" for _ in range(118)] + ["+" * 119 + "+"], [60, 60]]], ["1 <= rows, columns <= 120"], "O(rows · columns)", "O(rows · columns)")

E("number-dispenser", "Number Dispenser", "heap", "top-k", "medium", "smallest-number-in-infinite-set",
  "A machine holds all numbers 1, 2, 3 and so on without end. `steps` is a list of actions:\n\n- `[\"take\"]` gives out the smallest number that is in the machine, and removes it.\n- `[\"return\", number]` puts a number of at least 1 back. If it is still in the machine, nothing happens.\n\nReturn the numbers given out, in order.",
  '''
def number_dispenser(steps):
    # Everything from fresh on was never taken.
    fresh = 1
    returned, inside = [], set()
    given = []
    for step in steps:
        if step[0] == "return":
            number = step[1]
            if number < fresh and number not in inside:
                inside.add(number)
                heappush(returned, number)
        elif returned:
            number = heappop(returned)
            inside.remove(number)
            given.append(number)
        else:
            given.append(fresh)
            fresh += 1
    return given''', '''
def number_dispenser(steps):
    out, given = set(), []
    for step in steps:
        if step[0] == "return":
            out.discard(step[1])
        else:
            n = 1
            while n in out:
                n += 1
            out.add(n)
            given.append(n)
    return given''',
  [((" and number not in inside", ""), "wrong_duplicates"), (("number < fresh and ", ""), "misread")],
  ["The machine is endless. What do you really have to remember?", "The numbers that were never taken start at some value. Below it, only the returned ones are inside.", "Keep the first number that was never taken, and a heap of returned numbers. Returned ones are always smaller, so take from the heap first. A set stops the same number from being in the heap twice."],
  [[[["take"], ["take"], ["return", 1], ["take"], ["take"]]], [[["return", 5], ["take"]]]], ["1 and 2 go out, 1 comes back.", "5 was still inside."], lambda: [[[["take"]]], [[["take"], ["return", 1], ["return", 1], ["take"], ["take"]]], [[["take"], ["take"], ["take"], ["return", 3], ["return", 2], ["take"], ["take"]]]] + [[[["take"] if random.random() < .6 else ["return", r(1, 6)] for _ in range(n)] + [["take"]]] for n in (6, 9, 15, 25, 50, 90)] + [[[["take"] if i % 3 else ["return", r(1, 3000)] for i in range(9000)]]], ["1 <= len(steps) <= 9000"], "O(log n) per step", "O(n)")

E("band-of-players", "Band of Players", "heap", "top-k", "medium", "maximum-subsequence-score",
  "Musician i has a loudness `loud[i]` and a skill `skill[i]`. Choose exactly `size` musicians. The value of the band is the sum of their loudness times the lowest skill among them. Return the largest possible value.",
  '''
def band_of_players(loud, skill, size):
    band = []
    total = best = 0
    # From high to low skill: the newest member always has the lowest one.
    for s, volume in sorted(zip(skill, loud), reverse=True):
        heappush(band, volume)
        total += volume
        if len(band) > size:
            total -= heappop(band)
        if len(band) == size:
            best = max(best, total * s)
    return best''', '''
def band_of_players(loud, skill, size):
    return max(sum(loud[i] for i in c) * min(skill[i] for i in c) for c in combinations(range(len(loud)), size))''',
  [(("        if len(band) == size:\n            best", "        if True:\n            best"), "misread"), (("sorted(zip(skill, loud), reverse=True)", "sorted(zip(skill, loud))"), "misread")],
  ["If you fix the lowest skill in the band, whom else do you take?", "Go through the musicians from the highest skill down.", "At each musician, everyone before has at least this skill. So the best band with this lowest skill takes the loudest ones seen so far. Keep them in a heap of the wanted size and drop the quietest."],
  [[[3, 2, 4, 1], [5, 2, 4, 6], 3], [[4], [5], 1]], ["Musicians 0, 2 and 3: (3 + 4 + 1) × 4.", ""], lambda: [[[1, 9], [9, 1], 1], [[2, 2], [3, 3], 2], [[5, 1, 1], [1, 9, 9], 2]] + [[ints(n, 0, 9), ints(n, 0, 9), k] for n, k in ((4, 2), (5, 3), (7, 4), (9, 2), (12, 5), (14, 7))] + [[ints(12000, 0, 9999), ints(12000, 0, 9999), 4000]], ["1 <= size <= len(loud) = len(skill) <= 12000", "No value is negative"], "O(n log n)", "O(size)")

E("harvest-helpers", "Harvest Helpers", "heap", "top-k", "medium", "total-cost-to-hire-k-workers",
  "Helpers stand in a row, and `wages[i]` is what helper i asks for. You hire `count` helpers one after the other. Each time you look only at the first `view` and the last `view` people who are still in the row, or at everyone if fewer are left. You hire the one who asks for the least, and the one further left if there is a tie. Then the row closes up. Return the total wages.",
  '''
def harvest_helpers(wages, count, view):
    front, back = [], []
    left, right = 0, len(wages) - 1
    total = 0
    for _ in range(count):
        # Fill both groups. A person between them can join only one.
        while len(front) < view and left <= right:
            heappush(front, (wages[left], left))
            left += 1
        while len(back) < view and left <= right:
            heappush(back, (wages[right], right))
            right -= 1
        if not back or (front and front[0] <= back[0]):
            total += heappop(front)[0]
        else:
            total += heappop(back)[0]
    return total''', '''
def harvest_helpers(wages, count, view):
    row, total = wages[:], 0
    for _ in range(count):
        seen = sorted(set(range(min(view, len(row)))) | set(range(max(0, len(row) - view), len(row))))
        i = min(seen, key=lambda i: (row[i], i))
        total += row.pop(i)
    return total''',
  [(("while len(back) < view and left <= right:", "while len(back) < view and right >= 0:"), "wrong_duplicates"), ('''
def harvest_helpers(wages, count, view):
    return sum(sorted(wages)[:count])''', "misread")],
  ["After hiring someone at the front, who is new in your view?", "Two heaps: one for the front group, one for the back group.", "Fill both heaps up to the size of the view, taking people from the ends of the part nobody has looked at yet. Hire the cheaper top. On a tie take the front one, who stands further left. Refill before the next round."],
  [[[9, 4, 12, 3, 8, 5, 6], 2, 2], [[2, 6, 3], 2, 3]], ["4 and 5.", ""], lambda: [[[5], 1, 1], [[3, 3], 1, 1], [[9, 1, 9], 1, 1], [[9, 1, 9], 2, 1]] + [[ints(n, 1, 12), r(1, n), r(1, max(1, n // 2))] for n in (5, 7, 9, 15, 30, 60, 90)] + [[ints(15000, 1, 9999), 7000, 200]], ["1 <= count <= len(wages) <= 15000", "1 <= view"], "O((view + count) log view)", "O(view)")

E("guess-the-number", "Guess the Number", "binary-search", "binary-search", "easy", "guess-number-higher-or-lower",
  "A friend thinks of a whole number `secret` from 1 to `n` and answers each guess with higher, lower or right. You always guess the middle of what is still possible: if the numbers from low to high are left, you guess `(low + high) // 2`. Return the list of your guesses, up to and including the right one.",
  '''
def guess_the_number(n, secret):
    low, high = 1, n
    guesses = []
    while True:
        middle = (low + high) // 2
        guesses.append(middle)
        if middle == secret:
            return guesses
        # Every answer rules out half of the numbers, and the guess itself.
        if middle < secret:
            low = middle + 1
        else:
            high = middle - 1''', '''
def guess_the_number(n, secret):
    def go(numbers):
        g = numbers[(len(numbers) - 1) // 2] if len(numbers) % 2 == 0 else numbers[len(numbers) // 2]
        return [g] if g == secret else [g] + go(numbers[:g - numbers[0]] if secret < g else numbers[g - numbers[0] + 1:])
    return go(range(1, n + 1))''',
  [(("low = middle + 1", "low = middle"), "wrong_loop"), (("low, high = 1, n", "low, high = 0, n"), "wrong_start")],
  ["The answer to 50 is higher. What is the smallest number that is still possible?", "Keep the smallest and the largest possible number.", "Guess the middle. If the secret is higher, the lower end moves to one above the guess. If it is lower, the upper end moves to one below it. A million numbers need at most 20 guesses."],
  [[10, 6], [1, 1]], ["5, then 8, then 6.", ""], lambda: [[2, 1], [2, 2], [100, 1], [100, 100], [100, 50], [7, 3], [1000, 777], [2147483647, 1], [2147483647, 2147483647], [10**9, 123456789]], ["1 <= secret <= n < 2³¹"], "O(log n)", "O(log n)")

E("three-parent-seeds", "Three Parent Seeds", "dynamic-programming", "linear-dp", "easy", "n-th-tribonacci-number",
  "A plant has 0 seeds in year 0, and 1 seed each in years 1 and 2. From then on, the number of seeds is the sum of the three years before. Return the number of seeds in year `n`.",
  '''
def three_parent_seeds(n):
    a, b, c = 0, 1, 1
    for _ in range(n):
        # Move the three years on by one.
        a, b, c = b, c, a + b + c
    return a''', '''
def three_parent_seeds(n):
    @lru_cache(None)
    def seeds(y):
        return min(y, 1) if y < 3 else seeds(y - 1) + seeds(y - 2) + seeds(y - 3)
    return seeds(n)''',
  [(("a, b, c = 0, 1, 1", "a, b, c = 0, 1, 2"), "wrong_start"), (("return a", "return c"), "off_by_one")],
  ["Which years do you need to work out year 10?", "Three variables are enough.", "Hold the values of three years in a row. In every step drop the oldest and add the sum of all three. After n steps the first variable holds year n."],
  [[4], [0]], ["0, 1, 1, 2, 4.", ""], lambda: [[n] for n in (1, 2, 3, 5, 6, 10, 17, 25, 37, 60)], ["0 <= n <= 60"], "O(n)", "O(1)")

E("two-row-tiles", "Two Row Tiles", "dynamic-programming", "linear-dp", "medium", "domino-and-tromino-tiling",
  "A path is 2 fields wide and `n` fields long. You cover it completely with two kinds of tiles: a straight one of 2 fields, and an L-shaped one of 3 fields. Both can be turned, and tiles may not overlap or stick out. Return the number of different ways, modulo 1000000007.",
  '''
def two_row_tiles(n):
    # full: both rows end evenly. corner: one row is one field longer, two mirrored cases together.
    full_before, full, corner = 0, 1, 0
    for _ in range(n):
        full_before, full, corner = full, (full + full_before + corner) % 1000000007, (corner + 2 * full_before) % 1000000007
    return full''', '''
def two_row_tiles(n):
    ways = Counter({0: 1})
    for _ in range(n):
        new = Counter()
        for m, w in ways.items():
            # m tells which fields of this column are already covered.
            if m == 3:
                new[0] += w
            elif m == 0:
                for k in (0, 3, 1, 2):
                    new[k] += w
            else:
                new[3] += w
                new[3 - m] += w
        ways = new
    return ways[0] % 1000000007''',
  [(("full + full_before + corner", "full + full_before"), "misread"), (("2 * full_before", "full_before"), "misread")],
  ["Why is it not enough to know the number of ways for shorter, even paths?", "An L tile leaves an uneven end. Count the paths with an uneven end as well.", "Go column by column with two numbers: ways where both rows are equally long, and ways where one row sticks out by one. An even end comes from a standing tile, from two lying ones, or from an L tile that closes an uneven end."],
  [[3], [1]], ["Three ways with straight tiles, two with two L tiles.", ""], lambda: [[n] for n in (0, 2, 4, 5, 6, 7, 10, 30, 100, 9000)], ["0 <= n <= 9000"], "O(n)", "O(1)")

E("flip-to-match", "Flip to Match", "others", "bit-tricks", "medium", "minimum-flips-to-make-a-or-b-equal-to-c",
  "Two rows of switches are stored as the whole numbers `a` and `b`. A lamp is on if at least one of its two switches is on, so the lamps show `a | b`. You want them to show `goal`. In one flip you change one binary digit of `a` or of `b`. Return the smallest number of flips.",
  '''
def flip_to_match(a, b, goal):
    flips = 0
    while a or b or goal:
        x, y, lamp = a & 1, b & 1, goal & 1
        # On needs one switch. Off needs both switches off.
        flips += (x + y == 0) if lamp else x + y
        a >>= 1
        b >>= 1
        goal >>= 1
    return flips''', '''
def flip_to_match(a, b, goal):
    wrong = (a | b) ^ goal
    return bin(wrong).count("1") + bin(a & b & wrong).count("1")''',
  [(("if lamp else x + y", "if lamp else (x or y)"), "misread"), ('''
def flip_to_match(a, b, goal):
    return bin((a | b) ^ goal).count("1")''', "misread")],
  ["A lamp should be off, but both switches are on. How many flips?", "Each binary digit can be looked at alone.", "Compare the digits one by one. If the lamp should be on and both switches are off, one flip is enough. If it should be off, every switch that is on costs one flip."],
  [[4, 1, 2], [5, 2, 7]], ["", "It already fits."], lambda: [[0, 0, 0], [7, 7, 0], [0, 0, 7], [4, 2, 7], [8, 3, 5]] + [[r(0, m), r(0, m), r(0, m)] for m in (15, 15, 99, 999, 10**6, 10**9)], ["0 <= a, b, goal <= 10⁹"], "O(number of digits)", "O(1)")

# Top Interview 150 and Grind 75
E("take-out-the-weeds", "Take Out the Weeds", "arrays", "rewrite-in-place", "easy", "remove-element",
  "Remove every copy of `weed` from the list `bed` by changing the list itself. The other plants keep their order, and the list has no extra places at the end. Return nothing.",
  '''
def take_out_the_weeds(bed, weed):
    keep = 0
    for plant in bed:
        if plant != weed:
            bed[keep] = plant
            keep += 1
    del bed[keep:]''', '''
def take_out_the_weeds(bed, weed):
    while weed in bed:
        bed.remove(weed)''',
  [('''
def take_out_the_weeds(bed, weed):
    for plant in bed:
        if plant == weed:
            bed.remove(plant)''', "changed_while_looping"), ('''
def take_out_the_weeds(bed, weed):
    bed = [plant for plant in bed if plant != weed]''', "wrong_return")],
  ["What goes wrong if you remove items while looping over the list?", "One position reads, another one writes.", "Go through all plants. Copy each one you keep to the next free place at the front. At the end cut off the rest."],
  [[[3, 2, 2, 3], 3], [[1], 5]], ["", ""], lambda: [[[], 1], [[4, 4], 4], [[1, 1, 2], 1]] + [[ints(n, 0, 3), r(0, 3)] for n in (4, 7, 12, 30, 90)] + [[ints(9000, 0, 5), 3], [[2, 2, 1, 2, 2], 2]], ["0 <= len(bed) <= 9000"], "O(n)", "O(1)", compare="mutated_first_arg")

E("two-of-each-stamp", "Two of Each Stamp", "arrays", "rewrite-in-place", "medium", "remove-duplicates-from-sorted-array-ii",
  "A sorted list `stamps` holds many copies. Change the list itself so that each stamp stays at most twice, still sorted and without extra places at the end. Return nothing.",
  '''
def two_of_each_stamp(stamps):
    keep = 0
    for stamp in stamps:
        # Two places back is the same stamp only if there are two already.
        if keep < 2 or stamp != stamps[keep - 2]:
            stamps[keep] = stamp
            keep += 1
    del stamps[keep:]''', '''
def two_of_each_stamp(stamps):
    stamps[:] = [s for v, g in groupby(stamps) for s in list(g)[:2]]''',
  [(("keep - 2]", "keep - 1]"), "off_by_one"), (("if keep < 2 or stamp != stamps[keep - 2]:", "if keep < 1 or stamp != stamps[keep - 1]:"), "misread")],
  ["You are about to keep a stamp. How do you see that two copies are kept already?", "Compare it with the kept stamp two places back.", "Keep a write position. A stamp may stay if fewer than two are kept in all, or if it differs from the one two places before the write position. The list is sorted, so nothing else is needed."],
  [[[3, 3, 3, 5, 7, 7]], [[7, 7]]], ["", ""], lambda: [[[]], [[1]], [[5] * 5], [[0, 0, 1, 1, 1, 1, 2, 3, 3]]] + [[sorted(ints(n, 0, max(1, n // 4)))] for n in (5, 9, 15, 40, 90)] + [[sorted(ints(12000, 0, 2000))]], ["0 <= len(stamps) <= 12000"], "O(n)", "O(1)", compare="mutated_first_arg")

E("author-score", "Author Score", "arrays", "one-pass", "medium", "h-index",
  "`quotes[i]` says how often article i of an author was quoted. The score of an author is the largest number h so that at least h articles were quoted at least h times each. Return the score.",
  '''
def author_score(quotes):
    size = len(quotes)
    # More quotes than articles make no difference.
    amount = [0] * (size + 1)
    for quote in quotes:
        amount[min(quote, size)] += 1
    articles = 0
    for h in range(size, -1, -1):
        articles += amount[h]
        if articles >= h:
            return h''', '''
def author_score(quotes):
    return max(h for h in range(len(quotes) + 1) if sum(q >= h for q in quotes) >= h)''',
  [(("if articles >= h:", "if articles > h:"), "off_by_one"), ('''
def author_score(quotes):
    return sum(quotes) // len(quotes) if quotes else 0''', "misread")],
  ["Can the score be larger than the number of articles?", "Sort from many to few quotes, or count how many articles have each number.", "Count the articles for each number of quotes, and put everything above n into n. Go from n down and add up the articles seen. The first h with at least h articles is the score."],
  [[[4, 0, 7, 3, 2]], [[100]]], ["Three articles have at least 3 quotes.", ""], lambda: [[[]], [[0]], [[0, 0]], [[1, 1]], [[4, 4, 4, 4]]] + [[ints(n, 0, n + 2)] for n in (3, 5, 8, 15, 40, 90)] + [[ints(20000, 0, 30000)]], ["0 <= len(quotes) <= 20000", "0 <= quotes[i]"], "O(n)", "O(n)")

E("lucky-draw-box", "Lucky Draw Box", "hashing", "hash-lookup", "medium", "insert-delete-getrandom-o1",
  "A box keeps numbers in a row. `steps` is a list of actions, and each one gives an answer:\n\n- `[\"put\", x]`: adds x at the end of the row. The answer is True. If x is already there, nothing changes and the answer is False.\n- `[\"remove\", x]`: takes x out. The last number of the row moves into its place. The answer is True, or False if x is not there.\n- `[\"draw\", p]`: the answer is the number at place p, counted from 0. Such a place always exists. In a real raffle p would be random.\n\nReturn all answers in order. Every action should take the same short time, however full the box is.",
  '''
def lucky_draw_box(steps):
    row, place = [], {}
    answers = []
    for action, x in steps:
        if action == "draw":
            answers.append(row[x])
        elif action == "put":
            answers.append(x not in place)
            if x not in place:
                place[x] = len(row)
                row.append(x)
        else:
            answers.append(x in place)
            if x in place:
                # Fill the gap with the last number, so nothing else moves.
                gap, last = place[x], row[-1]
                row[gap] = last
                place[last] = gap
                row.pop()
                del place[x]
    return answers''', '''
def lucky_draw_box(steps):
    row, answers = [], []
    for action, x in steps:
        if action == "draw":
            answers.append(row[x])
            continue
        there = x in row
        answers.append(there if action == "remove" else not there)
        if action == "put" and not there:
            row += [x]
        if action == "remove" and there:
            row[row.index(x)] = row[-1]
            row = row[:-1]
    return answers''',
  [(("                place[last] = gap\n", ""), "misread"), (("                row[gap] = last\n", ""), "misread")],
  ["A list can draw quickly, a dictionary can search quickly. Which action is slow in each?", "Use both: the list holds the numbers, the dictionary their places.", "Adding goes at the end of the list. To remove, look up the place, move the last number there, update its place in the dictionary, and cut off the end. Drawing is one look into the list."],
  [[[['put', 7], ['put', 3], ['put', 9], ['remove', 7], ['draw', 0], ['remove', 5], ['draw', 1]]], [[["put", 4], ["put", 4]]]], ["After removing 7, the 9 stands at place 0.", ""],
  lambda: [[[["remove", 1]]], [[["put", 1], ["remove", 1], ["put", 1], ["draw", 0]]]] + [[(lambda box: [(lambda a, x: (box.append(x) if a == "put" and x not in box else (box.__setitem__(box.index(x), box[-1]), box.pop()) if a == "remove" and x in box else None, [a, x])[1])(*(("draw", r(0, len(box) - 1)) if box and random.random() < .3 else (random.choice(["put", "put", "remove"]), r(1, m)))) for _ in range(n)])([])] for n, m in ((6, 3), (10, 4), (15, 5), (25, 6), (50, 9), (90, 12), (150, 20))] + [[[["put", i] for i in range(4000)] + [["remove", i] for i in range(0, 4000, 2)] + [["draw", i] for i in range(2000)]]],
  ["1 <= len(steps) <= 8000"], "O(1) per step", "O(n)")

E("first-refrain", "First Refrain", "others", "text-matching", "easy", "find-the-index-of-the-first-occurrence-in-a-string",
  "Find the first place in the text `song` where the text `line` begins. Return its position, counted from 0, or -1 if the line does not appear. Try it without `find` or `index`.",
  '''
def first_refrain(song, line):
    # borders[i] is the longest start of line that also ends at i.
    borders, size = [0] * len(line), 0
    for i in range(1, len(line)):
        while size and line[i] != line[size]:
            size = borders[size - 1]
        size += line[i] == line[size]
        borders[i] = size
    fits = 0
    for i, letter in enumerate(song):
        while fits and letter != line[fits]:
            fits = borders[fits - 1]
        fits += letter == line[fits]
        if fits == len(line):
            return i - fits + 1
    return -1''', '''
def first_refrain(song, line):
    return song.find(line)''',
  [(("return i - fits + 1", "return i - fits"), "off_by_one"), (("            fits = borders[fits - 1]", "            fits = 0"), "misread")],
  ["How many letters do you compare if you try every place?", "Trying every place is fine for short texts. For long ones, use what you already know about the part that fitted.", "The simple way compares the line with the song at every place. The fast way first finds, for each beginning of the line, how much of it is repeated at its end. After a mismatch you go on from there instead of starting again."],
  [['lalaland', 'land'], ['sunrise', 'sunset']], ["", ""], lambda: [["a", "a"], ["a", "b"], ["ab", "abc"], ["aabaaabaaac", "aabaaac"], ["mississippi", "issip"]] + [[word(n, "ab"), word(m, "ab")] for n, m in ((8, 3), (15, 4), (30, 5), (60, 6), (90, 7))] + [["a" * 20000 + "b", "a" * 9000 + "b"]], ["1 <= len(song) <= 20001", "1 <= len(line)"], "O(n + m)", "O(m)")

E("all-flags-in-a-row", "All Flags in a Row", "sliding-window", "fixed-window", "hard", "substring-with-concatenation-of-all-words",
  "All texts in `flags` have the same length of at least 1, and a text can appear more than once. Find every place in `rope` where all flags hang directly one after another, in any order, each used exactly as often as it is in the list. Return the start positions, counted from 0, from small to large.",
  '''
def all_flags_in_a_row(rope, flags):
    size, count = len(flags[0]), len(flags)
    need = Counter(flags)
    starts = []
    # Pieces of this length can begin at any of these offsets.
    for offset in range(size):
        window = Counter()
        left = offset
        for right in range(offset, len(rope) - size + 1, size):
            piece = rope[right:right + size]
            window[piece] += 1
            # Too many of this piece: let go of pieces on the left.
            while window[piece] > need[piece]:
                window[rope[left:left + size]] -= 1
                left += size
            if right + size - left == size * count:
                starts.append(left)
    return sorted(starts)''', '''
def all_flags_in_a_row(rope, flags):
    size, whole = len(flags[0]), len(flags[0]) * len(flags)
    want = sorted(flags)
    return [i for i in range(len(rope) - whole + 1) if sorted(rope[j:j + size] for j in range(i, i + whole, size)) == want]''',
  [(("for offset in range(size):", "for offset in range(1):"), "misread"), (("return sorted(starts)", "return starts"), "wrong_order"), (("Counter(flags)", "Counter(set(flags))"), "wrong_duplicates")],
  ["How long is every match, and where can its pieces begin?", "Read the rope in pieces of one flag length, and slide a window over the pieces.", "For each offset smaller than the flag length, cut the rope into pieces. Slide a window over them and count its pieces. If a piece appears too often, drop pieces on the left. When the window has the full length, it is a match."],
  [['sunskyaskysun', ['sun', 'sky']], ["aaaa", ["a", "a"]]], ["sunsky at 0 and skysun at 7.", ""], lambda: [["", ["a"]], ["ab", ["b"]], ["abab", ["ab", "ab"]], ["wordgoodgoodgoodbestword", ["word", "good", "best", "good"]]] + [[word(n, "ab"), [word(s, "ab") for _ in range(k)]] for n, s, k in ((10, 1, 3), (15, 2, 2), (30, 2, 3), (60, 3, 2), (120, 2, 4))] + [["ab" * 8000, ["ab", "ba"] * 40], ["ab" * 6000, ["ab"] * 1500]], ["0 <= len(rope) <= 16000", "1 <= len(flags) <= 1500"], "O(n · flag length)", "O(flags)")

E("page-ranges", "Page Ranges", "arrays", "one-pass", "easy", "summary-ranges",
  "`pages` is a sorted list of different page numbers to print. Write it as short as possible, as a list of texts. A run of neighbouring numbers from a to b becomes `a-b`, and a single page a stays `a`. For example 1, 2, 3, 7 becomes `1-3` and `7`.",
  '''
def page_ranges(pages):
    ranges = []
    start = 0
    for i in range(len(pages)):
        # A run ends at the last page, or where the next number is missing.
        if i == len(pages) - 1 or pages[i + 1] != pages[i] + 1:
            first, last = pages[start], pages[i]
            ranges.append(str(first) if first == last else f"{first}-{last}")
            start = i + 1
    return ranges''', '''
def page_ranges(pages):
    out = []
    for _, g in groupby(enumerate(pages), lambda x: x[1] - x[0]):
        g = [v for _, v in g]
        out.append(f"{g[0]}-{g[-1]}" if len(g) > 1 else str(g[0]))
    return out''',
  [(("i == len(pages) - 1 or ", "i < len(pages) - 1 and "), "missed_empty"), (('str(first) if first == last else f"{first}-{last}"', 'f"{first}-{last}"'), "misread")],
  ["When do you know that a run is over?", "Look one number ahead.", "Remember where the current run began. If there is no next number or it is not one larger, write down the run and begin a new one."],
  [[[1, 2, 3, 7]], [[5]]], ["", ""], lambda: [[[]], [[0, 1]], [[0, 2, 4]], [[1, 2, 4, 5, 6, 9]]] + [[sorted(random.sample(range(1, 2 * n), n))] for n in (4, 7, 12, 30, 90)] + [[sorted(random.sample(range(1, 30000), 20000))]], ["0 <= len(pages) <= 20000", "0 <= pages[i]"], "O(n)", "O(1) besides the answer")

E("neighbour-on-the-right", "Neighbour on the Right", "trees", "tree-level-order", "medium", "populating-next-right-pointers-in-each-node-ii",
  "In a family photo, every level of a binary tree stands in one row. Everyone puts a hand on the shoulder of the next person to the right in the same row, also if they have different parents. Return a list of rows from top to bottom. A row holds one pair `[value, neighbour]` for each node from left to right, where `neighbour` is the value of the next node, or None for the last one.",
  '''
def neighbour_on_the_right(root):
    rows = []
    row = [root] if root else []
    while row:
        values = [node.val for node in row]
        rows.append([[value, after] for value, after in zip(values, values[1:] + [None])])
        row = [child for node in row for child in (node.left, node.right) if child]
    return rows''', '''
def neighbour_on_the_right(root):
    rows = []
    def walk(node, depth):
        if node:
            if depth == len(rows):
                rows.append([])
            if rows[depth]:
                rows[depth][-1][1] = node.val
            rows[depth].append([node.val, None])
            walk(node.left, depth + 1)
            walk(node.right, depth + 1)
    walk(root, 0)
    return rows''',
  [(("values[1:] + [None]", "values[1:]"), "off_by_one"), (("(node.left, node.right)", "(node.right, node.left)"), "wrong_order")],
  ["Who is next to the last child of the first parent?", "Put all nodes of one level in a list.", "Go level by level. Inside a level, each node's neighbour is simply the next one in the list. On sites with real links you can even walk along the links of the row above and need no extra list."],
  [[[6, 1, 8, 3, 5, None, 9]], [[]]], ["5 has 9 as its neighbour.", ""], lambda: [[[1]], [[1, 2]], [[1, None, 3]]] + [[anytree(n, 0, 20)] for n in (4, 5, 8, 12, 25, 60, 90, 3000)], ["The tree has 0 to 3000 nodes"], "O(n)", "O(width)", kinds=["tree"])

E("tree-on-a-string", "Tree on a String", "trees", "tree-depth-first", "medium", "flatten-binary-tree-to-linked-list",
  "Hang a binary tree on one long string: every node keeps no left child, and its right child is the next node in the order root, everything on the left, everything on the right. Use the nodes of the tree itself and return the root.",
  '''
def tree_on_a_string(root):
    node = root
    while node:
        if node.left:
            # The last node of the left side comes right before the right side.
            last = node.left
            while last.right:
                last = last.right
            last.right = node.right
            node.right = node.left
            node.left = None
        node = node.right
    return root''', '''
def tree_on_a_string(root):
    order = []
    def walk(n):
        if n:
            order.append(n.val)
            walk(n.left)
            walk(n.right)
    walk(root)
    top = None
    for v in reversed(order):
        top = TreeNode(v, None, top)
    return top''',
  [(("            last.right = node.right\n", ""), "misread"), (("            node.left = None\n", ""), "misread")],
  ["In which order do the nodes hang on the string?", "Where does the right side go when the left side moves to the right?", "For each node with a left side, find the last node of that side by always going right. Hang the old right side there. Then move the left side over to the right. Go on with the next node on the string."],
  [[[4, 2, 7, 1, 3, None, 9]], [[]]], ["4 2 1 3 7 9, each one the right child of the one before.", ""], lambda: [[[1]], [[1, 2]], [[1, None, 2]], [[1, 2, 3]]] + [[anytree(n, 0, 30)] for n in (4, 6, 9, 15, 30, 60, 90)] + [[anytree(900, 0, 99)]], ["The tree has 0 to 900 nodes"], "O(n)", "O(1)", kinds=["tree"], nodes_out=True)

E("patient-tree-reader", "Patient Tree Reader", "trees", "search-tree-order", "medium", "binary-search-tree-iterator",
  "A reader goes through a search tree from the smallest to the largest value, but only when asked. `steps` is a list of the words `next` and `more`. `next` gives the next larger value. `more` asks whether there is another one. `next` is only asked when there is. Return all answers in order. The reader should not collect all values at the start.",
  '''
def patient_tree_reader(root, steps):
    waiting = []

    def go_left(node):
        # Everyone on the way down to the left waits for their turn.
        while node:
            waiting.append(node)
            node = node.left

    go_left(root)
    answers = []
    for step in steps:
        if step == "more":
            answers.append(bool(waiting))
        else:
            node = waiting.pop()
            answers.append(node.val)
            go_left(node.right)
    return answers''', '''
def patient_tree_reader(root, steps):
    values, todo = [], [root]
    while todo:
        node = todo.pop()
        if node:
            values.append(node.val)
            todo += [node.left, node.right]
    values.sort(reverse=True)
    return [bool(values) if s == "more" else values.pop() for s in steps]''',
  [(("            go_left(node.right)\n", ""), "misread"), (("go_left(node.right)", "go_left(node.left)"), "wrong_loop")],
  ["Where is the smallest value of a search tree?", "Go left as far as you can and remember the way back.", "Put all nodes on the way to the left on a stack. The top is the next value. After giving it out, its right side comes next, so go into it and again as far left as possible. The stack never holds more than one way down."],
  [[[6, 2, 9, 1], ['next', 'more', 'next', 'next', 'next', 'more']], [[], ["more"]]], ["1, True, 2, 6, 9, False.", ""], lambda: [[[1], ["more", "next", "more"]]] + [(lambda v: [bst(v), (lambda left: [("next", left.__setitem__(0, left[0] - 1))[0] if left[0] and random.random() < .7 else "more" for _ in range(2 * n)])([n])])(random.sample(range(9 * n), n)) for n in (2, 3, 5, 8, 14, 30, 60, 90)] + [(lambda v: [bst(v), ["next"] * 2500 + ["more"]])(random.sample(range(99999), 2500))], ["The tree has 0 to 2500 nodes", "All values are different"], "O(1) per step on average", "O(height)", kinds=["tree", None])

E("full-theatre-tree", "Full Rows Tree", "trees", "tree-depth-first", "easy", "count-complete-tree-nodes",
  "In this binary tree every level is full, except perhaps the last one, and the nodes of the last level stand as far left as possible. Return the number of nodes. Try to look at far fewer nodes than there are.",
  '''
def full_rows_tree(root):
    count = 0
    while root:
        left = right = 1
        a, b = root.left, root.right
        while a:
            a, left = a.left, left + 1
        while b:
            b, right = b.right, right + 1
        if left == right:
            # Both outer edges are equally long, so the tree is full.
            return count + 2 ** left - 1
        # Go into the side that is not surely full.
        a, depth = root.right, 0
        while a:
            a, depth = a.left, depth + 1
        if depth == left - 1:
            count += 2 ** (left - 1)
            root = root.right
        else:
            count += 2 ** (left - 2)
            root = root.left
    return count''', '''
def full_rows_tree(root):
    return 1 + full_rows_tree(root.left) + full_rows_tree(root.right) if root else 0''',
  [(("return count + 2 ** left - 1", "return count + 2 ** left"), "off_by_one"), (("depth == left - 1", "depth == left"), "off_by_one")],
  ["How many nodes does a full tree with 4 levels have?", "At least one of the two subtrees is always completely full.", "Compare the length of the left edge and the right edge. If they are equal, the tree is full and has 2 to the power of its height, minus 1, nodes. Otherwise find out which subtree is full, count it with the formula and go on in the other one. Counting every node also works, but looks at all of them."],
  [[[7, 3, 9, 1, 4, 8, 12, 5]], [[]]], ["", ""], lambda: [[ints(n, 0, 99)] for n in (1, 2, 3, 4, 5, 7, 8, 11, 12, 13, 15, 16, 31, 40, 5000)], ["The tree has 0 to 5000 nodes"], "O(log² n)", "O(1)", kinds=["tree"])

E("closest-shelf-numbers", "Closest Shelf Numbers", "trees", "search-tree-order", "easy", "minimum-absolute-difference-in-bst",
  "A search tree holds at least two different numbers. Return the smallest difference between any two of them.",
  '''
def closest_shelf_numbers(root):
    best, before = inf, None
    waiting, node = [], root
    while waiting or node:
        while node:
            waiting.append(node)
            node = node.left
        node = waiting.pop()
        # In sorted order, the closest pair stands side by side.
        if before is not None:
            best = min(best, node.val - before)
        before = node.val
        node = node.right
    return best''', '''
def closest_shelf_numbers(root):
    values = []
    def walk(n):
        if n:
            values.append(n.val)
            walk(n.left)
            walk(n.right)
    walk(root)
    return min(abs(a - b) for a, b in combinations(values, 2)) if len(values) < 400 else min(b - a for a, b in zip(sorted(values), sorted(values)[1:]))''',
  [('''
def closest_shelf_numbers(root):
    best = inf
    todo = [root]
    while todo:
        node = todo.pop()
        for child in (node.left, node.right):
            if child:
                best = min(best, abs(node.val - child.val))
                todo.append(child)
    return best''', "misread"), (("if before is not None:", "if before:"), "missed_empty")],
  ["Is the closest partner of a number always its parent or child?", "Read the tree in the order left, node, right. What do you get?", "This order gives the values from small to large. Then only neighbours can be the closest pair. Remember the value before and compare."],
  [[[9, 5, 12, 3, 7]], [[0, None, 9]]], ["", ""], lambda: [[[5, 1]], [[10, 1, 30, None, 9]], [[0, None, 1, None, 7]]] + [[bst(random.sample(range(9 * n), n))] for n in (3, 5, 8, 14, 30, 60, 90)] + [[bst(random.sample(range(10**6), 3000))], [[0, None, 5]]], ["The tree has 2 to 3000 nodes", "All numbers are different and not negative"], "O(n)", "O(height)", kinds=["tree"])

E("flower-breeding", "Flower Breeding", "graphs", "breadth-first-search", "medium", "minimum-genetic-mutation",
  "The colour of a flower is a code of 8 letters, each `A`, `C`, `G` or `T`. In one breeding step exactly one letter changes, and the new code must be in the list `known`. Return the smallest number of steps from the code `start` to the code `goal`, or -1 if it cannot be done. If both are equal, return 0. The start does not have to be in the list.",
  '''
def flower_breeding(start, goal, known):
    left = set(known)
    queue = deque([(start, 0)])
    while queue:
        code, steps = queue.popleft()
        if code == goal:
            return steps
        for i in range(len(code)):
            for letter in "ACGT":
                other = code[:i] + letter + code[i + 1:]
                if other in left:
                    # Take it out at once, so no code is visited twice.
                    left.remove(other)
                    queue.append((other, steps + 1))
    return -1''', '''
def flower_breeding(start, goal, known):
    reach, steps = {start}, 0
    while goal not in reach:
        more = reach | {k for k in known if any(sum(a != b for a, b in zip(k, c)) == 1 for c in reach)}
        if more == reach:
            return -1
        reach, steps = more, steps + 1
    return steps''',
  [(("queue.popleft()", "queue.pop()"), "wrong_structure"), ('''
def flower_breeding(start, goal, known):
    return sum(a != b for a, b in zip(start, goal)) if goal in known or start == goal else -1''', "misread")],
  ["Which codes can you reach in one step?", "Codes are places, and a change of one letter is a link. You look for the shortest way.", "Search in waves from the start. For each code try all other letters at every place, and keep those in the list that you have not used yet. The first time you see the goal, the number of steps is the smallest."],
  [['AAAACCCC', 'AAGACCCT', ['AAGACCCC', 'AATACCCC', 'AAGACCCT']], ["AACCGGTT", "AACCGGTA", []]], ["", ""],
  lambda: [["AAAAAAAA", "AAAAAAAA", []], ["AAAAAAAA", "CCAAAAAA", ["CAAAAAAA", "CCAAAAAA"]], ["AAAAAAAA", "CCAAAAAA", ["CCAAAAAA"]], ["AAAAAAAA", "AAAAAAAC", ["CAAAAAAA", "CCAAAAAA", "ACAAAAAA", "AAAAAAAC"]]] + [["AAAAAAAA", "AAAAA" + g, sorted({"AAAAA" + word(3, "ACG") for _ in range(n)} | {"AAAAA" + g})] for n, g in ((4, "CCA"), (8, "GCA"), (10, "GGG"), (12, "CGC"), (16, "GCG"), (20, "GGC"))] + [["AAAAAAAA", "TTTTTTTT", sorted({word(8, "AT") for _ in range(900)} | {"T" * k + "A" * (8 - k) for k in range(1, 9)})]], ["0 <= len(known) <= 1000"], "O(codes · 8 · 4)", "O(codes)")

E("queens-count", "Peaceful Queens", "backtracking", "constraint-search", "hard", "n-queens-ii",
  "On an `n` by `n` board you want to place n queens so that no two share a row, a column or a diagonal. Return the number of different ways. Mirrored and turned boards count separately.",
  '''
def peaceful_queens(n):
    columns, falling, rising = set(), set(), set()

    def place(row):
        if row == n:
            return 1
        ways = 0
        for col in range(n):
            # Cells on one diagonal share row - col, or row + col.
            if col in columns or row - col in falling or row + col in rising:
                continue
            columns.add(col)
            falling.add(row - col)
            rising.add(row + col)
            ways += place(row + 1)
            columns.remove(col)
            falling.remove(row - col)
            rising.remove(row + col)
        return ways

    return place(0)''', '''
def peaceful_queens(n):
    boards = [()]
    for row in range(n):
        boards = [b + (c,) for b in boards for c in range(n) if all(c != q and abs(c - q) != row - i for i, q in enumerate(b))]
    return len(boards)''',
  [((" or row + col in rising", ""), "misread"), (("            columns.remove(col)\n", ""), "misread")],
  ["How many queens stand in each row?", "Go row by row and try every column that is still free.", "Keep three sets: used columns and used diagonals of both kinds. A cell is free if its column, row - col and row + col are all new. Add them, go to the next row, and take them out again afterwards."],
  [[4], [1]], ["", ""], lambda: [[n] for n in (2, 3, 5, 6, 7, 8)] + [[0], [9]], ["0 <= n <= 9"], "O(n!)", "O(n)")

E("folded-map", "Folded Map", "others", "simulation", "medium", "construct-quad-tree",
  "A square map has a side length that is a power of two, and each field is 0 or 1. Fold it into a short form: if all fields are equal, the form is just that number. Otherwise cut the square into four equal squares, and the form is a list of their forms: top left, top right, bottom left, bottom right. Return the form of `field`.",
  '''
def folded_map(field):
    def fold(top, left, size):
        if size == 1:
            return field[top][left]
        half = size // 2
        parts = [fold(top, left, half), fold(top, left + half, half),
                 fold(top + half, left, half), fold(top + half, left + half, half)]
        # Four equal numbers make one larger square of that number.
        if parts[0] in (0, 1) and parts.count(parts[0]) == 4:
            return parts[0]
        return parts

    return fold(0, 0, len(field))''', '''
def folded_map(field):
    if len({v for row in field for v in row}) == 1:
        return field[0][0]
    h = len(field) // 2
    return [folded_map([row[a:a + h] for row in field[b:b + h]]) for b in (0, h) for a in (0, h)]''',
  [(("fold(top, left + half, half),\n                 fold(top + half, left, half)", "fold(top + half, left, half),\n                 fold(top, left + half, half)"), "wrong_order"), (("            return parts[0]\n", "            return parts\n"), "misread")],
  ["What is the form of a single field?", "The four quarters are maps of the same kind.", "Write a function for a square with a given corner and size. A single field is its number. Otherwise fold the four quarters. If all four give the same number, return this number, else the list of four."],
  [[[[1, 1], [0, 1]]], [[[1, 1], [1, 1]]]], ["", ""], lambda: [[[[0]]], [[[1]]], [[[0, 0], [0, 1]]]] + [[grid(n, n, 0, 1)] for n in (2, 4, 4, 8)] + [[[[1 if x < n // 2 and y >= n // 4 else 0 for x in range(n)] for y in range(n)]] for n in (4, 8, 16, 128)], ["1 <= len(field) <= 128, a power of two"], "O(n²)", "O(log n) besides the answer")

E("stars-on-one-line", "Stars on One Line", "others", "number-theory", "hard", "max-points-on-a-line",
  "`stars` lists different points `[x, y]` with whole numbers. Return the largest number of stars that lie on one straight line.",
  '''
def stars_on_one_line(stars):
    if len(stars) < 3:
        return len(stars)
    best = 0
    for i, (x, y) in enumerate(stars):
        slopes = Counter()
        for a, b in stars[i + 1:]:
            dx, dy = a - x, b - y
            step = gcd(dx, dy)
            # One fixed sign, so that both directions give the same slope.
            if dx < 0 or (dx == 0 and dy < 0):
                step = -step
            slopes[dx // step, dy // step] += 1
        best = max(best, max(slopes.values(), default=0) + 1)
    return best''', '''
def stars_on_one_line(stars):
    if len(stars) < 3:
        return len(stars)
    return max(sum((b[0] - a[0]) * (c[1] - a[1]) == (b[1] - a[1]) * (c[0] - a[0]) for c in stars) for a, b in combinations(stars, 2))''',
  [(("            if dx < 0 or (dx == 0 and dy < 0):\n                step = -step\n", ""), "misread"), (("slopes[dx // step, dy // step] += 1", "slopes[dy / dx if dx else 0] += 1"), "misread")],
  ["All stars on a line through one given star have something in common. What?", "Fix one star and count the directions to all others.", "Write each direction as a pair (dx, dy) divided by their greatest common divisor, with a fixed sign. Equal pairs lie on the same line. The largest count plus the fixed star is the best line through it. Fractions as decimals can be slightly wrong, so avoid them."],
  [[[[1, 1], [2, 2], [3, 3], [1, 4]]], [[[0, 0]]]], ["", ""], lambda: [[[]], [[[1, 2], [3, 4]]], [[[0, 0], [0, 5], [0, 9]]], [[[0, 0], [5, 0], [9, 0], [1, 1]]], [[[2, 2], [1, 1], [3, 3], [0, 5]]], [[[0, 0], [94911151, 94911150], [94911152, 94911151]]]] + [[(lambda s: random.sample(s, len(s)))([list(p) for p in {(r(0, m), r(0, m)) for _ in range(n)}])] for n, m in ((5, 3), (8, 4), (12, 5), (20, 9), (40, 12))] + [[[[i, i * i % 997] for i in range(500)]]], ["0 <= len(stars) <= 500"], "O(n²)", "O(n)")

E("two-stamp-trades", "Two Stamp Trades", "dynamic-programming", "state-dp", "hard", "best-time-to-buy-and-sell-stock-iii",
  "`prices` lists the price of a stamp for each day. You can make at most two trades: buy one stamp and sell it on a later day. You must sell before you buy again, and you can do that on the same day. Return the largest total profit, or 0 if no trade pays off.",
  '''
def two_stamp_trades(prices):
    # The most money you can have in each of the four situations.
    first_bought = second_bought = -inf
    first_sold = second_sold = 0
    for price in prices:
        first_bought = max(first_bought, -price)
        first_sold = max(first_sold, first_bought + price)
        second_bought = max(second_bought, first_sold - price)
        second_sold = max(second_sold, second_bought + price)
    return second_sold''', '''
def two_stamp_trades(prices):
    def one(p):
        low, best = inf, 0
        for x in p:
            low = min(low, x)
            best = max(best, x - low)
        return best
    if len(prices) > 2000:
        left, low, best = [], inf, 0
        for x in prices:
            low = min(low, x)
            best = max(best, x - low)
            left.append(best)
        high, right, answer = -inf, 0, 0
        for i in range(len(prices) - 1, -1, -1):
            high = max(high, prices[i])
            right = max(right, high - prices[i])
            answer = max(answer, right + left[i])
        return answer
    return max((one(prices[:i]) + one(prices[i:]) for i in range(len(prices) + 1)), default=0)''',
  [(("return second_sold", "return first_sold"), "misread"), ('''
def two_stamp_trades(prices):
    return sum(max(0, b - a) for a, b in zip(prices, prices[1:]))''', "misread")],
  ["In which situations can you be on any day?", "Bought once, sold once, bought twice, sold twice. Keep the best amount of money for each.", "Go through the days and update the four amounts in this order. Buying takes the price away from the best amount before it, selling adds it. The last amount also covers one trade or none."],
  [[[2, 5, 1, 3, 0, 6]], [[7, 6, 4]]], ["2 to 5 and 0 to 6.", ""], lambda: [[[]], [[1]], [[1, 5]], [[1, 2, 3, 4, 5]], [[1, 9, 2, 8, 3, 7]]] + [[ints(n, 0, 20)] for n in (4, 6, 9, 20, 60, 90)] + [[ints(20000, 0, 9999)]], ["0 <= len(prices) <= 20000"], "O(n)", "O(1)")

E("two-pile-queue", "Two Pile Queue", "stack", "matching-stack", "easy", "implement-queue-using-stacks",
  "At a kitchen window, plates can only be put on top of a pile or taken from its top. With two piles you can still serve them in the order they came. `steps` is a list of actions:\n\n- `[\"push\", plate]` puts a plate into the queue.\n- `[\"pop\"]` takes out the plate that has waited longest.\n- `[\"peek\"]` only looks at that plate.\n- `[\"empty\"]` asks whether no plate is waiting.\n\nReturn the answers of all `pop`, `peek` and `empty` steps in order. `pop` and `peek` come only when a plate is waiting. Use two lists, and only `append`, `pop` and the last item.",
  '''
def two_pile_queue(steps):
    arriving, serving = [], []
    answers = []
    for action, *plate in steps:
        if action == "push":
            arriving.append(plate[0])
            continue
        if action == "empty":
            answers.append(not arriving and not serving)
            continue
        if not serving:
            # Turning the pile over puts the oldest plate on top.
            while arriving:
                serving.append(arriving.pop())
        answers.append(serving[-1])
        if action == "pop":
            serving.pop()
    return answers''', '''
def two_pile_queue(steps):
    queue, answers = deque(), []
    for s in steps:
        if s[0] == "push":
            queue.append(s[1])
        elif s[0] == "empty":
            answers.append(len(queue) == 0)
        else:
            answers.append(queue[0])
            if s[0] == "pop":
                queue.popleft()
    return answers''',
  [(("        if not serving:\n", "        if True:\n"), "misread"), (("not arriving and not serving", "not serving"), "misread")],
  ["What happens to the order when you move a whole pile, plate by plate, onto another one?", "One pile takes new plates, the other one serves.", "New plates go on the first pile. To serve, take from the second one. Only when it is empty, turn the first pile over onto it. Each plate moves once, so this is fast on average."],
  [[[['push', 4], ['push', 8], ['pop'], ['push', 6], ['peek'], ['empty']]], [[["empty"]]]], ["4 is served first. Then 8 is next, before 6.", ""],
  lambda: [[[["push", 5], ["pop"], ["empty"]]], [[["push", 1], ["push", 2], ["pop"], ["push", 3], ["pop"], ["pop"]]]] + [[(lambda c: [(lambda a: (c.__setitem__(0, c[0] + (a == "push") - (a == "pop")), [a, r(1, 99)] if a == "push" else [a])[1])(random.choice(["push", "push", "pop", "peek", "empty"] if c[0] else ["push", "push", "empty"])) for _ in range(n)])([0])] for n in (6, 9, 14, 25, 50, 90, 200)] + [[[["push", i] for i in range(4000)] + [["pop"] for _ in range(4000)]]],
  ["1 <= len(steps) <= 8000"], "O(1) per step on average", "O(n)")
