"""Well-known LeetCode questions, in our own words. To keep the packs short, every solution here is called `f`. The real name comes from the id,
and the level from content/questions.json."""
import json
import pathlib
import random
import re
from placement_1 import bst, ints, word
r = random.randint
KNOWN = json.loads((pathlib.Path(__file__).resolve().parents[3] / "content/questions.json").read_text(encoding="utf8"))


def pack():
    """A new pack and the function that fills it."""
    rows = []
    def E(slug, id, title, topic, method, statement, solution, second, wrong, hints, shown, whys, more, limits, time, space, **k):
        name = lambda code: re.sub(r"\bf\(", id.replace("-", "_") + "(", code)
        fix = lambda w: (name(w), "misread") if isinstance(w, str) else ((name(w[0]), w[1]) if isinstance(w[0], str) else (tuple(map(name, w[0])), w[1]))
        rows.append(dict(id=id, title=title, topic=topic, method=method, level=KNOWN[slug]["level"], leetcode=slug, statement=statement, solution=name(solution), second=name(second),
                         wrong=[fix(w) for w in wrong], hints=hints, shown=shown, whys=whys, more=more, limits=limits, time=time, space=space, **k))
    return rows, E


def grid(rows, columns, a, b): return [ints(columns, a, b) for _ in range(rows)]
def words(n, size=5, letters="abc"): return [word(r(1, size), letters) for _ in range(n)]


def tree(n, a=0, b=9):
    """A random tree with n nodes, level by level."""
    out, i, count = [r(a, b)], 0, 1
    while i < len(out):
        if out[i] is not None:
            for _ in range(2):
                more = count < n and random.random() < .75
                out.append(r(a, b) if more else None)
                count += more
        i += 1
        if count < n and all(v is None for v in out[i:]):
            out[-1] = r(a, b)
            count += 1
    while out[-1] is None:
        out.pop()
    return out


P, E = pack()
T, N1 = ["tree"], ["tree", None]

E("majority-element-ii", "loud-voters", "The Loud Parties", "arrays", "one-pass",
  "In a small town, `votes` holds the party number of every vote. A party is loud if it got more than one third of all votes. Return all loud parties, from the smallest number to the largest.",
  '''
def f(votes):
    # At most two parties can have more than a third.
    a = b = None
    count_a = count_b = 0
    for vote in votes:
        if vote == a:
            count_a += 1
        elif vote == b:
            count_b += 1
        elif count_a == 0:
            a, count_a = vote, 1
        elif count_b == 0:
            b, count_b = vote, 1
        else:
            count_a -= 1
            count_b -= 1
    return sorted(p for p in {a, b} if p is not None and votes.count(p) > len(votes) // 3)''', '''
def f(votes):
    return sorted(p for p, n in Counter(votes).items() if 3 * n > len(votes))''',
  [(("> len(votes) // 3", ">= len(votes) // 3"), "off_by_one"), '''
def f(votes):
    return [max(set(votes), key=votes.count)]'''],
  ["How many parties can have more than a third of the votes?", "At most two. Keep two candidates and a counter for each.", "A vote for a candidate raises its counter. A vote for somebody else takes a free place or lowers both counters. At the end, count both candidates again to be sure."],
  [[[4, 7, 4, 7, 4, 9, 7]], [[1, 2, 3]]], ["4 and 7 have three of seven votes each.", "One vote of three is exactly a third, not more."],
  lambda: [[[5]], [[1, 2]], [[2, 2, 2]], [[1, 1, 2, 3]], [[3, 1, 2, 1, 1, 3, 3, 1]], [[1, 2, 3, 3, 3, 4, 4, 4]], [[5, 1, 2, 2, 2, 1, 1]]] + [[ints(n, 1, 3)] for n in (6, 9, 12, 30, 61)] + [[ints(9000, 1, 3)]],
  ["1 <= len(votes) <= 50000"], "O(n)", "O(1)")

E("two-sum-iv-input-is-a-bst", "orchard-two-trees", "Two Trees in the Orchard", "trees", "search-tree-order",
  "A binary search tree holds the prices of young fruit trees, all different. You have a voucher over `k` that must be used up with exactly two different trees. Return True if two prices add up to `k`, otherwise False.",
  '''
def f(root, k):
    seen = set()
    def visit(node):
        if not node:
            return False
        if k - node.val in seen:
            return True
        seen.add(node.val)
        return visit(node.left) or visit(node.right)
    return visit(root)''', '''
def f(root, k):
    prices, stack = [], [root]
    while stack:
        node = stack.pop()
        if node:
            prices.append(node.val)
            stack += [node.left, node.right]
    return any(a + b == k for a, b in combinations(prices, 2))''',
  [(("        if k - node.val in seen:\n            return True\n        seen.add(node.val)\n", "        seen.add(node.val)\n        if k - node.val in seen:\n            return True\n"), "wrong_order")],
  ["When you look at one price, which other price do you need?", "Remember every price you have seen in a set.", "Walk through the tree in any order. If k minus the current price is in the set, you have the pair. Check before you add the current price, so that no tree is used twice."],
  [[[20, 12, 31, 8, 15], 46], [[6, 4, 9], 12]], ["15 + 31 = 46.", "6 + 6 would need the same tree twice."],
  lambda: [[[5], 10], [[2, 1, 3], 4], [[2, 1, 3], 6], [[0, -1, 1], 0]] + [[bst(random.sample(range(-40, 40), n)), r(-40, 40)] for n in (4, 6, 9, 15, 30)] + [[bst(random.sample(range(0, 60000, 2), 4000)), 30001]],
  ["1 <= number of nodes <= 10000"], "O(n)", "O(n)", kinds=N1)

E("check-if-the-sentence-is-pangram", "full-letter-box", "The Full Letter Box", "hashing", "hash-lookup",
  "A printer has a box for each lower-case letter from a to z. `text` holds the letters that came in today, only lower-case letters. Return True if every one of the 26 letters came in at least once.",
  '''
def f(text):
    return len(set(text)) == 26''', '''
def f(text):
    return all(letter in text for letter in "abcdefghijklmnopqrstuvwxyz")''',
  [(("len(set(text)) == 26", "len(text) >= 26"), "misread")],
  ["Does it matter how often a letter came in?", "A set keeps each letter once.", "Put the letters into a set and count them. With only lower-case letters possible, 26 different ones mean that all are there."],
  [["jackdawslovemybigsphinxofquartz"], ["abcxyz"]], ["All 26 letters are there.", "Most letters are missing."],
  lambda: [["a"], ["abcdefghijklmnopqrstuvwxyz"], ["abcdefghijklmnopqrstuvwxy"], ["zyxwvutsrqponmlkjihgfedcba"], ["a" * 40]] + [[word(n, "abcdefghijklmnopqrstuvwxyz")] for n in (26, 60, 90, 120, 400)] + [[word(900, "abcdefghijklmnopqrstuvwxy")]],
  ["1 <= len(text) <= 1000"], "O(n)", "O(1)")

E("reshape-the-matrix", "carpet-tiles-reshape", "New Shape for the Carpet", "arrays", "matrix-walk",
  "A carpet is a grid of tiles. You want to lay the same tiles as a grid with `r` rows and `c` columns. Take them row by row from the old carpet and lay them row by row in the new one. If the number of tiles does not fit exactly, return the old grid.",
  '''
def f(carpet, r, c):
    tiles = [tile for row in carpet for tile in row]
    if len(tiles) != r * c:
        return carpet
    return [tiles[i:i + c] for i in range(0, len(tiles), c)]''', '''
def f(carpet, r, c):
    rows, columns = len(carpet), len(carpet[0])
    if rows * columns != r * c:
        return carpet
    return [[carpet[(i * c + j) // columns][(i * c + j) % columns] for j in range(c)] for i in range(r)]''',
  [(("range(0, len(tiles), c)", "range(0, len(tiles), r)"), "misread"), (("return carpet\n", "return []\n"), "wrong_return")],
  ["What do the old and the new carpet have in common?", "The order of the tiles, row by row.", "Write all tiles into one list. If its length is r * c, cut it into pieces of c tiles. Otherwise return the old grid."],
  [[[[3, 8, 1], [6, 2, 7]], 3, 2], [[[5, 4], [9, 0]], 3, 1]], ["The tiles 3, 8, 1, 6, 2, 7 now stand in pairs.", "Four tiles do not fill three places."],
  lambda: [[[[1]], 1, 1], [[[1, 2]], 2, 1], [[[1], [2]], 1, 2], [[[1, 2], [3, 4]], 1, 4], [[[1, 2], [3, 4]], 4, 1]] + [[grid(a, b, 0, 99), c, d] for a, b, c, d in ((3, 4, 6, 2), (4, 6, 3, 8), (5, 5, 5, 4), (6, 6, 9, 4), (40, 30, 24, 50))],
  ["1 <= rows, columns, r, c <= 300"], "O(rows * columns)", "O(rows * columns)")

E("largest-perimeter-triangle", "kite-frame-sticks", "Sticks for a Kite", "greedy", "sort-then-pick",
  "You have sticks with the lengths `sticks`. Choose three that form a triangle with a real area: each stick must be shorter than the other two together. Return the largest possible sum of the three lengths, or 0 if no triangle is possible.",
  '''
def f(sticks):
    sticks = sorted(sticks, reverse=True)
    for i in range(len(sticks) - 2):
        # For the longest stick, the next two are the best partners.
        if sticks[i] < sticks[i + 1] + sticks[i + 2]:
            return sum(sticks[i:i + 3])
    return 0''', '''
def f(sticks):
    return max((a + b + c for a, b, c in combinations(sorted(sticks), 3) if a + b > c), default=0)''',
  [(("sticks[i] < sticks", "sticks[i] <= sticks"), "off_by_one"), (("reverse=True", "reverse=False"), "wrong_order")],
  ["If the longest stick is fixed, which two others are best?", "The two next shorter ones. If they are too short, no others help.", "Sort from long to short. Check three neighbours at a time. The first three that work have the largest sum."],
  [[[4, 9, 14, 5, 8]], [[3, 7, 10]]], ["14 < 9 + 8, so the sum is 31.", "3 + 7 is not longer than 10."],
  lambda: [[[1, 1, 1]], [[1, 1, 2]], [[1, 2, 3, 6]], [[2, 2, 3, 9]], [[1, 2, 4, 8, 16]]] + [[ints(n, 1, 60)] for n in (3, 4, 6, 10, 25)] + [[[2**i for i in range(20)]], [ints(9000, 1, 10**6)]],
  ["3 <= len(sticks) <= 10000", "1 <= sticks[i] <= 1000000"], "O(n log n)", "O(n)")

E("find-first-palindromic-string-in-the-array", "mirror-name-tag", "The First Mirror Name", "two-pointers", "opposite-ends",
  "Name tags lie in a row. A name is a mirror name if it reads the same from both sides. Return the first mirror name in `tags`, or an empty text if there is none.",
  '''
def f(tags):
    for tag in tags:
        left, right = 0, len(tag) - 1
        while left < right and tag[left] == tag[right]:
            left += 1
            right -= 1
        if left >= right:
            return tag
    return ""''', '''
def f(tags):
    return next((tag for tag in tags if tag == tag[::-1]), "")''',
  [(("left >= right", "left > right"), "off_by_one"), (('return ""', "return tags[0]"), "missed_empty")],
  ["How do you check one name?", "Compare it from both ends.", "Go through the tags in order. Move two pointers towards each other while the letters are equal. If they meet, this is the answer."],
  [[["tom", "anna", "bob"]], [["kim", "lea"]]], ["anna stands before bob.", "No name reads the same from both sides."],
  lambda: [[["a"]], [["ab"]], [["ab", "aa"]], [["abca", "abcba"]], [["ab", "ba", "aba"]]] + [[words(n, 6, "ab" if n < 9 else "abc")] for n in (3, 5, 8, 12, 30)] + [[["ab"] * 90 + ["abba"]]],
  ["1 <= len(tags) <= 100", "1 <= len(tags[i]) <= 100"], "O(total length)", "O(1)")

E("maximum-score-after-splitting-a-string", "sun-rain-week", "Rain First, Sun Later", "arrays", "prefix-sum",
  "`days` is a text of 0 for a rainy day and 1 for a sunny day. Split it into two parts with at least one day each. The score is the number of rainy days in the left part plus the number of sunny days in the right part. Return the best possible score.",
  '''
def f(days):
    rain, sun = 0, days.count("1")
    best = 0
    # The last day must stay in the right part.
    for day in days[:-1]:
        if day == "0":
            rain += 1
        else:
            sun -= 1
        best = max(best, rain + sun)
    return best''', '''
def f(days):
    return max(days[:i].count("0") + days[i:].count("1") for i in range(1, len(days)))''',
  [(("days[:-1]", "days"), "off_by_one"), (("            sun -= 1", "            pass"), "pointer_not_moved")],
  ["What changes in the score when the split moves one day to the right?", "One day leaves the right part and joins the left part.", "Count all sunny days first. Then move the split from left to right: a rainy day adds one on the left, a sunny day is lost on the right. Keep the best score."],
  [["0100111"], ["11"]], ["0100 and 111 give 3 + 3.", "Only 1 and 1 is possible."],
  lambda: [["00"], ["01"], ["10"], ["111"], ["000"], ["1100"]] + [[word(n, "01")] for n in (5, 8, 13, 40, 400)],
  ["2 <= len(days) <= 500"], "O(n)", "O(1)")

E("binary-search-tree-to-greater-sum-tree", "savings-ladder-tree", "The Savings Ladder", "trees", "search-tree-order",
  "A binary search tree holds different amounts of money. Change every node: its new value is its old value plus all old values in the tree that are larger. Return the root of the changed tree.",
  '''
def f(root):
    total = 0
    def visit(node):
        nonlocal total
        if node:
            # Right, node, left: that is from large to small.
            visit(node.right)
            total += node.val
            node.val = total
            visit(node.left)
    visit(root)
    return root''', '''
def f(root):
    nodes, queue = [], [root]
    for node in queue:
        if node:
            nodes.append(node)
            queue += [node.left, node.right]
    old = [n.val for n in nodes]
    for n in nodes:
        n.val = sum(v for v in old if v >= n.val)
    return root''',
  [(("            visit(node.right)\n            total += node.val\n            node.val = total\n            visit(node.left)", "            visit(node.left)\n            total += node.val\n            node.val = total\n            visit(node.right)"), "wrong_order")],
  ["In which order must you visit the nodes so that all larger values come first?", "Right side, node, left side.", "Walk through the tree from the largest to the smallest value and carry a running sum. Add the value of the node to the sum and write the sum into the node."],
  [[[8, 3, 12, 1, 5]], [[4, 2]]], ["12 stays 12, 8 becomes 20, 5 becomes 25, and so on.", "4 stays, 2 becomes 6."],
  lambda: [[[1]], [[1, None, 2]], [[2, 1, 3]], [[0, -2, 4]]] + [[bst(random.sample(range(0, 90), n))] for n in (4, 6, 9, 14, 30, 60)] + [[bst(random.sample(range(10**5), 1500))]],
  ["1 <= number of nodes <= 2000", "All values are different"], "O(n)", "O(height)", kinds=T, nodes_out=True)

E("minimum-moves-to-equal-array-elements", "lift-all-but-one", "Lift All but One", "arrays", "one-pass",
  "Flags hang at different heights. One move lifts all flags but one by 1 metre. Return the smallest number of moves until all flags hang at the same height.",
  '''
def f(heights):
    # Lifting all but one is the same as lowering that one.
    lowest = min(heights)
    return sum(height - lowest for height in heights)''', '''
def f(heights):
    heights = sorted(heights)
    moves = 0
    while heights[0] != heights[-1]:
        step = heights[-1] - heights[0]
        heights = sorted([h + step for h in heights[:-1]] + [heights[-1]])
        moves += step
    return moves''',
  [(("height - lowest for", "max(heights) - height for"), "misread"), (("sum(height - lowest for height in heights)", "max(heights) - lowest"), "misread")],
  ["Look only at the differences. What does one move change?", "Lifting all but one flag looks the same as lowering that one flag by 1.", "All flags must come down to the lowest one. So add up how far each flag is above the lowest."],
  [[[4, 7, 5]], [[9, 9]]], ["3 + 1 + 0 moves.", "They are already equal."],
  lambda: [[[5]], [[1, 2]], [[2, 1, 1]], [[-3, 0, 3]], [[0, 0, 7]]] + [[ints(n, -9, 9)] for n in (3, 4, 6, 9, 15)] + [[ints(9000, 0, 10**5)]],
  ["1 <= len(heights) <= 100000"], "O(n)", "O(1)")

E("meeting-rooms-iii", "busiest-karaoke-room", "The Busiest Karaoke Room", "heap", "event-sweep",
  "A karaoke bar has rooms 0 to `n - 1`. `bookings` holds pairs `[start, end]`, and all starts are different. Groups get their room in the order of their start. A group takes the free room with the smallest number. If no room is free at its start, it waits until the first room gets free, takes the smallest such room, and still stays for its full time. A room is free again exactly at the end time. Return the room that is used most often. With a tie, return the smallest number.",
  '''
def f(n, bookings):
    free = list(range(n))
    busy = []
    used = [0] * n
    for start, end in sorted(bookings):
        while busy and busy[0][0] <= start:
            heappush(free, heappop(busy)[1])
        if free:
            room = heappop(free)
        else:
            # Wait for the first room. The stay moves back by the same time.
            ready, room = heappop(busy)
            end += ready - start
        heappush(busy, (end, room))
        used[room] += 1
    return used.index(max(used))''', '''
def f(n, bookings):
    until, used = [0] * n, [0] * n
    for start, end in sorted(bookings):
        ready = [room for room in range(n) if until[room] <= start]
        room = ready[0] if ready else until.index(min(until))
        until[room] = max(start, until[room]) + end - start
        used[room] += 1
    return max(range(n), key=lambda room: (used[room], -room))''',
  [(("            end += ready - start\n", ""), "misread"), (("busy[0][0] <= start", "busy[0][0] < start"), "off_by_one")],
  ["Which two questions come up for every group?", "Which free room is the smallest, and which busy room ends first?", "Use one heap for the free room numbers and one for the busy rooms with their end time. Before each group, move all rooms that have ended to the free heap. If none is free, take the earliest one and shift the end."],
  [[2, [[1, 8], [2, 5], [3, 6], [4, 9]]], [3, [[0, 4], [5, 7], [8, 9]]]], ["Room 1 takes the groups from 2 and 3, room 0 takes those from 1 and 4. Both have two, and 0 is the smaller number.", "Room 0 is always free again."],
  lambda: [[1, [[0, 5]]], [1, [[0, 5], [1, 2], [3, 9]]], [2, [[0, 10], [1, 5], [2, 7], [3, 4]]], [4, [[18, 19], [3, 12], [17, 19], [2, 13], [7, 10]]]] + [[k, [[s, s + r(1, 12)] for s in random.sample(range(2 * n), n)]] for k, n in ((2, 5), (3, 8), (3, 12), (5, 30), (4, 60))] + [[50, [[s, s + r(1, 200)] for s in random.sample(range(9000), 4000)]]],
  ["1 <= n <= 100", "1 <= len(bookings) <= 100000", "0 <= start < end"], "O(m log m + m log n)", "O(n + m)")

E("maximize-distance-to-closest-person", "quiet-bench-seat", "The Quietest Place on the Bench", "arrays", "one-pass",
  "A long bench has places in a row. `places[i]` is 1 if somebody sits there and 0 if the place is free. At least one place is taken and at least one is free. Choose the free place that is as far as possible from the nearest person. Return this distance.",
  '''
def f(places):
    taken = [i for i, person in enumerate(places) if person]
    # At both ends you can sit right at the edge.
    best = max(taken[0], len(places) - 1 - taken[-1])
    for left, right in zip(taken, taken[1:]):
        best = max(best, (right - left) // 2)
    return best''', '''
def f(places):
    taken = [i for i, person in enumerate(places) if person]
    return max(min(abs(i - t) for t in taken) for i in range(len(places)))''',
  [(("max(taken[0], len(places) - 1 - taken[-1])", "0"), "missed_empty"), (("(right - left) // 2", "right - left - 1"), "misread")],
  ["Where is the best place in a gap between two people? And in a gap at the edge?", "In the middle, or right at the edge.", "Note the places of all people. A gap between two of them gives half its length. The free part before the first and after the last person counts in full."],
  [[[1, 0, 0, 0, 0, 1, 0]], [[0, 0, 0, 1]]], ["The middle of the gap is 2 away from both sides.", "Place 0 is 3 away."],
  lambda: [[[0, 1]], [[1, 0]], [[1, 0, 1]], [[1, 0, 0, 1]], [[0, 0, 1, 0, 0, 0]]] + [[(lambda a: [0, 1] + a)([int(random.random() < p) for _ in range(n)])] for n, p in ((4, .3), (8, .3), (15, .2), (40, .1), (90, .05), (9000, .001))],
  ["2 <= len(places) <= 20000"], "O(n)", "O(n)")

E("kth-distinct-string-in-an-array", "kth-single-sock", "The k-th Single Sock", "hashing", "counting",
  "Socks come out of the washing machine, and `socks` holds their patterns in order. A sock is single if its pattern appears only once in the whole list. Return the pattern of the `k`-th single sock, counted from 1 in the order of the list. If there are fewer than `k`, return an empty text.",
  '''
def f(socks, k):
    count = Counter(socks)
    for sock in socks:
        if count[sock] == 1:
            k -= 1
            if k == 0:
                return sock
    return ""''', '''
def f(socks, k):
    single = [s for i, s in enumerate(socks) if s not in socks[:i] + socks[i + 1:]]
    return single[k - 1] if k <= len(single) else ""''',
  [(("count[sock] == 1", "count[sock] >= 1"), "misread"), (("if k == 0", "if k < 0"), "off_by_one")],
  ["When do you know that a pattern appears only once?", "Only after the whole list. So count first.", "Count all patterns. Then walk through the list again and lower k for each single sock. When k reaches 0, this is the sock."],
  [[["dots", "red", "stripes", "red", "blue"], 2], [["a", "a"], 1]], ["The single ones are dots, stripes and blue.", "No sock is single."],
  lambda: [[["a"], 1], [["a"], 2], [["a", "b"], 2], [["b", "a", "b"], 1], [["z", "y", "x"], 3]] + [[words(n, 2, "abcd"), r(1, 4)] for n in (4, 6, 10, 20, 60)] + [[words(1000, 3, "abcdefghij"), 9]],
  ["1 <= k <= len(socks) <= 1000"], "O(n)", "O(n)")

E("remove-sub-folders-from-the-filesystem", "top-level-boxes", "Boxes Inside Boxes", "others", "text-matching",
  "In an attic, boxes stand in boxes. A path like `/toys/cars` means the box cars inside the box toys. `paths` lists different boxes that you want to carry down. If a box is inside another box of the list, at any depth, it comes along by itself. Return only the paths that you really have to carry, in alphabetical order.",
  '''
def f(paths):
    carry = []
    # In sorted order, a box comes before everything inside it.
    for path in sorted(paths):
        # The slash keeps /toy apart from /toys.
        if not carry or not path.startswith(carry[-1] + "/"):
            carry.append(path)
    return carry''', '''
def f(paths):
    known = set(paths)
    def inside(path):
        parts = path.split("/")
        return any("/".join(parts[:i]) in known for i in range(2, len(parts)))
    return sorted(path for path in paths if not inside(path))''',
  [((' + "/"', ""), "off_by_one"), (("sorted(paths)", "paths"), "wrong_order")],
  ["After sorting, where does a box stand compared with its content?", "Right before it. So compare with the last box you decided to carry.", "Sort the paths. A path belongs to the last kept box if it starts with that box and a slash. Otherwise keep it."],
  [[["/toys", "/toys/cars", "/books/old", "/toy"]], [["/a/b", "/a/c"]]], ["cars is inside toys. /toy is a different box.", "Neither is inside the other."],
  lambda: [[["/a"]], [["/a", "/a/b/c"]], [["/a/b/c", "/a/b"]], [["/ab", "/a"]], [["/a/b", "/a/bc", "/a/b/c"]]] + [[sorted({"".join("/" + word(r(1, 2), "ab") for _ in range(r(1, 4))) for _ in range(n)}, key=len, reverse=True)] for n in (4, 7, 12, 25, 60)] + [[sorted({"".join("/" + word(2, "abcd") for _ in range(r(2, 6))) for _ in range(2000)}, key=len)]],
  ["1 <= len(paths) <= 40000", "All paths are different"], "O(n log n)", "O(n)")

E("shift-2d-grid", "moving-picture-wall", "The Moving Picture Wall", "arrays", "matrix-walk",
  "Pictures hang in a grid. In one step every picture moves one place to the right. The last picture of a row moves to the start of the next row, and the very last picture moves to the top left corner. Return the grid after `k` steps.",
  '''
def f(wall, k):
    rows, columns = len(wall), len(wall[0])
    line = [picture for row in wall for picture in row]
    k %= len(line)
    # The last k pictures come to the front.
    line = line[len(line) - k:] + line[:len(line) - k]
    return [line[i * columns:(i + 1) * columns] for i in range(rows)]''', '''
def f(wall, k):
    n, m = len(wall), len(wall[0])
    new = [[0] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            place = (i * m + j + k) % (n * m)
            new[place // m][place % m] = wall[i][j]
    return new''',
  [(("line[len(line) - k:] + line[:len(line) - k]", "line[k:] + line[:k]"), "misread"), (("    k %= len(line)\n", ""), "missed_empty")],
  ["What does the grid look like if you write it as one long row?", "Then one step is a rotation by one place.", "Write all pictures into one list. Move the last k % n of them to the front. Cut the list into rows again."],
  [[[[4, 8, 2], [9, 1, 7]], 2], [[[3], [5], [6]], 4]], ["1 and 7 come to the front.", "Four steps are the same as one."],
  lambda: [[[[1]], 5], [[[1, 2]], 0], [[[1, 2]], 1], [[[1, 2], [3, 4]], 4], [[[1, 2], [3, 4]], 9]] + [[grid(n, m, 0, 99), k] for n, m, k in ((3, 4, 5), (4, 3, 12), (5, 5, 99), (2, 9, 7), (50, 50, 77))],
  ["1 <= rows, columns <= 50", "0 <= k <= 100"], "O(rows * columns)", "O(rows * columns)")

E("convert-a-number-to-hexadecimal", "robot-paint-code", "The Paint Code", "others", "bit-tricks",
  "A paint robot reads numbers only in base 16, with the digits 0 to 9 and a to f. Return the code of `number` as a text without zeros in front. For a negative number use the 32 bit form (two's complement): it looks like the number plus 2 to the power of 32. Do not use a ready-made function such as hex().",
  '''
def f(number):
    if number == 0:
        return "0"
    # Keep 32 bits. That also gives a negative number its right form.
    number &= 0xFFFFFFFF
    code = ""
    while number:
        code = "0123456789abcdef"[number & 15] + code
        number >>= 4
    return code''', '''
def f(number):
    return format(number % 2**32, "x")''',
  [(('    if number == 0:\n        return "0"\n', ""), "missed_empty"), (("    number &= 0xFFFFFFFF\n", "    number = abs(number)\n"), "misread")],
  ["How many bits does one digit in base 16 stand for?", "Four. So take the last four bits again and again.", "First cut the number to 32 bits with & 0xFFFFFFFF. Then take number & 15 as the last digit, put it in front of the code and shift by 4 bits, until nothing is left. Zero is a special case."],
  [[300], [-2]], ["300 = 1 * 256 + 2 * 16 + 12.", "2 to the power of 32 minus 2."],
  lambda: [[0], [1], [15], [16], [255], [256], [-1], [2**31 - 1], [-2**31], [-300], [r(1, 10**6)], [r(-10**9, -1)]],
  ["-2147483648 <= number <= 2147483647"], "O(1)", "O(1)")

E("out-of-boundary-paths", "marble-off-the-table", "The Marble Falls off the Table", "dynamic-programming", "grid-dp",
  "A table is a grid with `rows` and `columns`. A marble lies on the field in row `r`, column `c`. In each move it rolls one field up, down, left or right. When it leaves the table, it stays on the floor. Return the number of ways in which it can leave the table within at most `moves` moves, modulo 1000000007.",
  '''
def f(rows, columns, moves, r, c):
    mod = 1000000007
    ways = {(r, c): 1}
    fallen = 0
    for _ in range(moves):
        after = defaultdict(int)
        for (a, b), count in ways.items():
            for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= x < rows and 0 <= y < columns:
                    after[x, y] = (after[x, y] + count) % mod
                else:
                    fallen = (fallen + count) % mod
        ways = after
    return fallen''', '''
def f(rows, columns, moves, r, c):
    @cache
    def go(a, b, left):
        if not (0 <= a < rows and 0 <= b < columns):
            return 1
        if left == 0:
            return 0
        return go(a + 1, b, left - 1) + go(a - 1, b, left - 1) + go(a, b + 1, left - 1) + go(a, b - 1, left - 1)
    return go(r, c, moves) % 1000000007''',
  [(("        ways = after\n", "        ways.update(after)\n"), "changed_while_looping"), (("range(moves)", "range(moves - 1)"), "off_by_one")],
  ["What do you have to know after each move?", "For each field, in how many ways the marble can lie there now.", "Start with one way for the start field. In every move, spread the ways of each field to its four neighbours. Ways that leave the table are added to the answer and stop there."],
  [[2, 3, 2, 0, 1], [1, 1, 3, 0, 0]], ["One way with one move, up. Five more with two moves.", "Every first move leaves the table."],
  lambda: [[1, 1, 0, 0, 0], [3, 3, 1, 1, 1], [3, 3, 2, 1, 1], [1, 5, 3, 0, 2], [2, 2, 3, 0, 0], [4, 4, 5, 1, 2], [3, 5, 8, 2, 4], [6, 6, 10, 3, 3], [8, 7, 20, 0, 6], [20, 20, 40, 10, 10]],
  ["1 <= rows, columns <= 50", "0 <= moves <= 50"], "O(moves * rows * columns)", "O(rows * columns)")

E("binary-gap", "lamp-post-gap", "The Longest Gap between Lights", "others", "bit-tricks",
  "The binary form of `n` shows a street: 1 is a lamp that is on, 0 a lamp that is off. Return the longest distance between two neighbouring lamps that are on, with only lamps that are off between them. Two lit lamps side by side have distance 1. If fewer than two lamps are on, return 0.",
  '''
def f(n):
    longest = 0
    last = None
    place = 0
    while n:
        if n & 1:
            if last is not None:
                longest = max(longest, place - last)
            last = place
        n >>= 1
        place += 1
    return longest''', '''
def f(n):
    parts = bin(n)[2:].strip("0").split("1")
    return max((len(gap) + 1 for gap in parts[1:-1]), default=0)''',
  [(("            last = place\n", "            last = last or place\n"), "pointer_not_moved"), (("place - last)", "place - last - 1)"), "off_by_one")],
  ["Which place do you have to remember while you walk along the street?", "The place of the last lamp that was on.", "Read the bits from the right with n & 1 and n >> 1. At each 1, compare its place with the place of the 1 before, and keep the longest distance."],
  [[37], [64]], ["37 is 100101 in binary: the distances are 3 and 2.", "Only one lamp is on."],
  lambda: [[1], [2], [3], [5], [6], [9], [22], [8], [1000000000], [2**29 + 1], [r(1, 5000)], [r(10**6, 10**9)]],
  ["1 <= n <= 1000000000"], "O(log n)", "O(1)")

# ---------------------------------------------------------------- 7
E("add-digits", "one-digit-left", "Until One Digit Is Left", "others", "number-theory",
  "Add all digits of `number`. If the result has more than one digit, add its digits again, and so on. Return the single digit that is left.",
  '''
def f(number):
    if number == 0:
        return 0
    # A number and the sum of its digits leave the same rest when divided by 9.
    return 1 + (number - 1) % 9''', '''
def f(number):
    while number > 9:
        number = sum(int(digit) for digit in str(number))
    return number''',
  [(("1 + (number - 1) % 9", "number % 9"), "missed_empty"), '''
def f(number):
    return sum(int(digit) for digit in str(number))'''],
  ["Work out the answer for 1 to 20. Do you see a pattern?", "The answers repeat after every 9 numbers.", "The simple way is a loop that adds the digits. The short way uses the pattern 1 to 9: it is 1 + (number - 1) % 9, and only 0 gives 0."],
  [[947], [30]], ["9 + 4 + 7 = 20, and 2 + 0 = 2.", "3 + 0 = 3."],
  lambda: [[0], [1], [9], [10], [18], [19], [99], [100], [999999999], [2**31 - 1], [r(100, 10**6)], [r(10**6, 10**9)]],
  ["0 <= number <= 2147483647"], "O(1)", "O(1)")

E("find-if-path-exists-in-graph", "island-ferry-reach", "Can You Get There by Ferry?", "graphs", "union-find",
  "Islands have the numbers 0 to `n - 1`. `ferries` holds pairs `[a, b]`: a ferry sails between a and b in both directions. Return True if you can get from the island `start` to the island `goal`, changing ferries as often as you like.",
  '''
def f(n, ferries, start, goal):
    boss = list(range(n))
    def find(island):
        while boss[island] != island:
            boss[island] = boss[boss[island]]
            island = boss[island]
        return island
    for a, b in ferries:
        boss[find(a)] = find(b)
    return find(start) == find(goal)''', '''
def f(n, ferries, start, goal):
    near = defaultdict(list)
    for a, b in ferries:
        near[a].append(b)
        near[b].append(a)
    seen, queue = {start}, [start]
    for island in queue:
        for other in near[island]:
            if other not in seen:
                seen.add(other)
                queue.append(other)
    return goal in seen''',
  [(("boss[find(a)] = find(b)", "boss[a] = b"), "pointer_not_moved"), '''
def f(n, ferries, start, goal):
    return start == goal or [start, goal] in ferries or [goal, start] in ferries'''],
  ["Do you need the way, or only whether there is one?", "Only groups of connected islands matter.", "Join both islands of each ferry into one group. At the end, start and goal must be in the same group. A walk from start that marks every island it reaches works too."],
  [[5, [[0, 3], [3, 4], [1, 2]], 0, 4], [3, [[0, 1]], 0, 2]], ["Change at island 3.", "No ferry goes to island 2."],
  lambda: [[1, [], 0, 0], [2, [], 0, 1], [2, [[1, 0]], 0, 1], [4, [[0, 1], [2, 3]], 1, 3], [4, [[0, 1], [2, 3], [1, 2]], 0, 3]] + [[n, [random.sample(range(n), 2) for _ in range(m)], r(0, n - 1), r(0, n - 1)] for n, m in ((5, 3), (8, 7), (12, 9), (30, 25), (60, 50))] + [[6000, [[i, i + 1] for i in range(5999) if i != 3000], 0, 5999]],
  ["1 <= n <= 200000", "0 <= len(ferries) <= 200000"], "O(n + m)", "O(n)")

E("count-odd-numbers-in-an-interval-range", "left-side-houses", "Houses on the Odd Side", "others", "number-theory",
  "On one side of a street, all house numbers are odd. Return how many odd numbers there are from `low` to `high`, both included.",
  '''
def f(low, high):
    # (x + 1) // 2 odd numbers lie between 1 and x.
    return (high + 1) // 2 - low // 2''', '''
def f(low, high):
    return sum(number % 2 for number in range(low, high + 1))''',
  [(("(high + 1) // 2 - low // 2", "(high - low) // 2"), "off_by_one"), (("(high + 1) // 2", "high // 2"), "off_by_one")],
  ["How many odd numbers are there from 1 to x?", "(x + 1) // 2. Now use the difference of two such counts.", "Count the odd numbers up to high, and take away those below low. Below low there are low // 2 odd numbers."],
  [[4, 11], [6, 6]], ["5, 7, 9 and 11.", "6 is even."],
  lambda: [[0, 0], [1, 1], [0, 1], [1, 2], [2, 3], [3, 7], [2, 8], [10, 99], [0, 20000], [777, 7777], [r(0, 500), r(500, 5000)]],
  ["0 <= low <= high <= 1000000000"], "O(1)", "O(1)")

def ladder(n, size, letters):
    pool = list({word(size, letters) for _ in range(n)})
    return [word(size, letters), random.choice(pool), pool]

E("word-ladder-ii", "all-short-word-bridges", "All Shortest Word Bridges", "graphs", "breadth-first-search",
  "You want to turn the word `begin` into the word `end`. In each step you change exactly one letter, and every new word must be in the list `words`. All words have the same length and are different. Return all shortest ways, each as the list of its words from `begin` to `end`, in any order. If there is no way or `begin` equals `end`, return an empty list.",
  '''
def f(begin, end, words):
    if begin == end:
        return []
    left = set(words) - {begin}
    # before[word] holds all words that lead to it on a shortest way.
    before = defaultdict(list)
    level = {begin}
    while level and end not in level:
        new = set()
        for old in sorted(level):
            for i in range(len(old)):
                for letter in "abcdefghijklmnopqrstuvwxyz":
                    other = old[:i] + letter + old[i + 1:]
                    if other in left:
                        new.add(other)
                        before[other].append(old)
        # Remove a word only after its whole level is done.
        left -= new
        level = new
    def ways(current):
        if current == begin:
            return [[begin]]
        return [way + [current] for old in before[current] for way in ways(old)]
    return ways(end)''', '''
def f(begin, end, words):
    if begin == end:
        return []
    near = lambda a, b: sum(x != y for x, y in zip(a, b)) == 1
    ways = [[begin]]
    used = {begin}
    while ways:
        done = [way for way in ways if way[-1] == end]
        if done:
            return done
        ways = [way + [w] for way in ways for w in words if w not in used and near(way[-1], w)]
        used |= {way[-1] for way in ways}
    return []''',
  [(("                        before[other].append(old)", "                        before[other] = [old]"), "misread")],
  ["The shortest way is a job for a search level by level. What must you store to get all ways?", "For each word, all words of the level before that lead to it.", "Search level by level and note for each new word every word it came from. Remove words from the list only when a level is complete, so that other ways can still reach them. Then walk back from the end and collect the ways."],
  [["cold", "warm", ["cord", "card", "ward", "warm", "word", "worm"]], ["cat", "dog", ["cot", "dot"]]], ["From cord you can go over card or word, and from word over ward or worm.", "dog is not in the list."],
  lambda: [["a", "b", ["b"]], ["a", "a", ["a", "b"]], ["ab", "cd", ["cb", "ad", "cd"]], ["ab", "cd", ["cb", "cd"]], ["aa", "bb", ["ab", "cc"]]] + [ladder(n, s, l) for n, s, l in ((6, 2, "abc"), (10, 3, "abc"), (16, 3, "abc"), (30, 3, "abcd"), (30, 4, "abc"), (60, 4, "abcd"))] + [ladder(400, 4, "abcdef")],
  ["1 <= len(words) <= 500", "1 <= len(begin) <= 5", "At most 100000 ways"], "O(n * length * 26) plus the size of the answer", "O(n)", compare="return_unordered")

E("count-elements-with-maximum-frequency", "most-seen-birds", "The Birds Seen Most Often", "hashing", "counting",
  "A bird watcher notes the number of every kind of bird she sees in `seen`. Find the highest count that any kind has. Return how many notes belong to kinds with exactly this count.",
  '''
def f(seen):
    counts = Counter(seen).values()
    highest = max(counts)
    return sum(count for count in counts if count == highest)''', '''
def f(seen):
    top = max(seen.count(bird) for bird in seen)
    return sum(seen.count(bird) == top for bird in seen)''',
  [(("sum(count for count in counts if count == highest)", "highest"), "misread"), (("sum(count for", "sum(1 for"), "wrong_return")],
  ["Can several kinds share the highest count?", "Yes, and then all their notes count.", "Count each kind. Find the largest count. Add up the counts of all kinds that reach it."],
  [[[3, 8, 3, 5, 8]], [[7, 7, 7, 2]]], ["3 and 8 were seen twice each, so 4 notes.", "7 was seen three times."],
  lambda: [[[1]], [[1, 2]], [[2, 2]], [[1, 2, 3, 3]], [[5, 5, 6, 6, 7, 7]]] + [[ints(n, 1, 6)] for n in (5, 8, 14, 40, 100)],
  ["1 <= len(seen) <= 100", "1 <= seen[i] <= 100"], "O(n)", "O(n)")

E("minimum-time-to-make-rope-colorful", "party-chain-lights", "No Two Equal Lights", "greedy", "sort-then-pick",
  "Lights hang on a chain. `colours[i]` is the letter of the colour of light i, and `seconds[i]` is the time you need to take it off. Two lights with the same colour must not hang next to each other. When you take a light off, its neighbours become neighbours of each other. Return the smallest total time to fix the chain.",
  '''
def f(colours, seconds):
    total = 0
    # The most expensive light of the current group stays.
    keep = 0
    for i, time in enumerate(seconds):
        if i > 0 and colours[i] == colours[i - 1]:
            total += min(keep, time)
            keep = max(keep, time)
        else:
            keep = time
    return total''', '''
def f(colours, seconds):
    total = i = 0
    for _, group in groupby(colours):
        size = len(list(group))
        part = seconds[i:i + size]
        total += sum(part) - max(part)
        i += size
    return total''',
  [(("keep = max(keep, time)", "keep = time"), "pointer_not_moved"), (("total += min(keep, time)", "total += time"), "misread")],
  ["How many lights may stay in a group of equal neighbours?", "Only one. Which one do you leave?", "In each group, keep the light that takes the longest and remove all others. In one walk: when the colour repeats, add the smaller of the two times and carry the larger one."],
  [["rrgbbb", [4, 2, 9, 3, 5, 1]], ["abc", [1, 2, 3]]], ["Remove the red light with 2 and the blue ones with 3 and 1.", "Nothing to do."],
  lambda: [["a", [5]], ["aa", [1, 2]], ["aa", [2, 1]], ["aaa", [3, 3, 3]], ["abab", [1, 1, 1, 1]], ["aabaa", [1, 2, 3, 4, 1]]] + [[word(n, "ab"), ints(n, 1, 20)] for n in (5, 8, 14, 40, 90)] + [[word(9000, "abc"), ints(9000, 1, 10**4)]],
  ["1 <= len(colours) == len(seconds) <= 100000"], "O(n)", "O(1)")

E("license-key-formatting", "train-car-plates", "Car Plates in Groups", "others", "simulation",
  "A plate has letters, digits and dashes. Write it anew: remove all old dashes, turn every letter into upper case, and put dashes so that every group has exactly `k` characters. Only the first group may be shorter, but not empty. If there is no letter and no digit, return an empty text.",
  '''
def f(plate, k):
    signs = plate.replace("-", "").upper()
    # The rest of the division is the short first group.
    first = len(signs) % k
    groups = [signs[:first]] if first else []
    groups += [signs[i:i + k] for i in range(first, len(signs), k)]
    return "-".join(groups)''', '''
def f(plate, k):
    out = ""
    size = 0
    for c in reversed(plate):
        if c == "-":
            continue
        if size and size % k == 0:
            out = "-" + out
        out = c.upper() + out
        size += 1
    return out''',
  [(("[signs[:first]] if first else []", "[signs[:first]]"), "missed_empty"), (("first = len(signs) % k", "first = 0"), "wrong_start")],
  ["From which side must you count the groups?", "From the right, because only the first group may be short.", "Clean the text first. The first group has len % k characters, if that is not 0. Then cut the rest into groups of k and join everything with dashes."],
  [["ab-9c4-d", 4], ["x7-kk", 2]], ["AB9C4D has 6 characters: 2 and then 4.", "Two full groups."],
  lambda: [["a", 1], ["a", 5], ["---", 3], ["abc", 1], ["-a-b-c-", 2], ["2-4A0r7-4k", 3]] + [[word(n, "abX49-"), k] for n, k in ((6, 2), (9, 3), (15, 4), (40, 5), (90, 7), (9000, 6))],
  ["1 <= len(plate) <= 100000", "1 <= k <= 10000"], "O(n)", "O(n)")

E("self-dividing-numbers", "polite-numbers", "Polite Numbers", "others", "number-theory",
  "A number is polite if it can be divided by each of its own digits without a rest. A number with the digit 0 is never polite. Return all polite numbers from `low` to `high`, both included, in rising order.",
  '''
def f(low, high):
    def polite(number):
        rest = number
        while rest:
            rest, digit = divmod(rest, 10)
            if digit == 0 or number % digit:
                return False
        return True
    return [number for number in range(low, high + 1) if polite(number)]''', '''
def f(low, high):
    return [n for n in range(low, high + 1) if "0" not in str(n) and not any(n % int(d) for d in str(n))]''',
  [(("range(low, high + 1)", "range(low, high)"), "off_by_one"), (("number % digit", "rest % digit"), "misread")],
  ["How do you get the digits of a number one by one?", "Divide by 10: the rest is the last digit.", "For each number, take its digits off with divmod. If a digit is 0 or does not divide the whole number, it is not polite. Check for 0 first, because you cannot divide by 0."],
  [[30, 50], [101, 110]], ["For example 36 can be divided by 3 and by 6.", "Every number has a 0, so none is polite."],
  lambda: [[1, 1], [10, 10], [11, 11], [1, 22], [120, 130], [90, 99], [660, 672], [1, 500], [990, 1200], [1, 9000]],
  ["1 <= low <= high <= 10000"], "O(n log n)", "O(1) besides the answer")

E("sequential-digits", "stairs-in-numbers", "Numbers Like Stairs", "backtracking", "arrangements",
  "A number is a stair if every digit is exactly 1 larger than the digit before it, like 4567. Return all stairs with at least two digits from `low` to `high`, both included, in rising order.",
  '''
def f(low, high):
    stairs = []
    # Every stair is a piece of 123456789.
    for size in range(2, 10):
        for start in range(10 - size):
            number = int("123456789"[start:start + size])
            if low <= number <= high:
                stairs.append(number)
    return stairs''', '''
def f(low, high):
    queue = list(range(1, 10))
    found = []
    for number in queue:
        if low <= number <= high and number > 9:
            found.append(number)
        last = number % 10
        if last < 9:
            queue.append(number * 10 + last + 1)
    return found''',
  [(("range(10 - size)", "range(9 - size)"), "off_by_one"), (("range(2, 10)", "range(2, 9)"), "off_by_one")],
  ["How many stairs are there at all?", "Very few: each one is a piece of the text 123456789.", "Go through all lengths from 2 to 9 and all starts. Cut out the piece, turn it into a number and keep it if it lies in the range. Short pieces first gives the right order."],
  [[50, 400], [500, 550]], ["The stairs are 56, 67, 78, 89, 123, 234 and 345.", "The next one would be 567."],
  lambda: [[10, 11], [10, 12], [12, 12], [89, 123], [90, 122], [100, 300], [1000, 13000], [10, 10**9], [58, 155], [123456789, 10**9], [10**8, 123456788]],
  ["10 <= low <= high <= 1000000000"], "O(1)", "O(1)")

E("check-completeness-of-a-binary-tree", "stacked-cans-tree", "The Perfect Pile of Cans", "trees", "tree-level-order",
  "Cans are stacked like a binary tree. The pile is complete if every level except the last is full, and on the last level all cans stand as far left as possible. Return True if the tree is complete, otherwise False.",
  '''
def f(root):
    queue = deque([root])
    gap = False
    while queue:
        node = queue.popleft()
        if not node:
            gap = True
            continue
        # A can after a gap means that something is missing before it.
        if gap:
            return False
        queue.append(node.left)
        queue.append(node.right)
    return True''', '''
def f(root):
    places = []
    def visit(node, place):
        if node:
            places.append(place)
            visit(node.left, 2 * place)
            visit(node.right, 2 * place + 1)
    visit(root, 1)
    return max(places) == len(places)''',
  [(("            gap = True\n            continue\n", "            continue\n"), "misread"), '''
def f(root):
    def depth(node):
        return 1 + max(depth(node.left), depth(node.right)) if node else 0
    def fine(node):
        return not node or 0 <= depth(node.left) - depth(node.right) <= 1 and fine(node.left) and fine(node.right)
    return fine(root)'''],
  ["In level order, where may a gap be?", "Only after the very last can.", "Go through the tree level by level and also put missing children into the queue. If a real node comes after a missing one, the tree is not complete."],
  [[[7, 3, 9, 1]], [[7, 3, 9, None, 4]]], ["The last level starts on the left.", "The left place under 3 is empty."],
  lambda: [[[1]], [[1, 2]], [[1, None, 2]], [[1, 2, 3, 4, 5, None, 6]], [[1, 2, 3, 4, None, 5]], [[1, 2, 3, None, None, 4, 5]], [[1, 2, 3, 4, 5, 6, 7]], [[1, 2, 3, 4, 5, 6]]] + [[tree(n)] for n in (6, 12)] + [[list(range(1, n))] for n in (30, 1500)] + [[list(range(1, 60)) + [None, 5]]],
  ["1 <= number of nodes <= 2000"], "O(n)", "O(n)", kinds=T)

E("divide-array-into-equal-pairs", "matching-gloves", "Matching Gloves", "hashing", "counting",
  "`gloves` holds the pattern number of each glove. You want to put all gloves into pairs, and both gloves of a pair must have the same pattern. Return True if no glove is left over.",
  '''
def f(gloves):
    return all(count % 2 == 0 for count in Counter(gloves).values())''', '''
def f(gloves):
    alone = set()
    for glove in gloves:
        alone ^= {glove}
    return not alone''',
  [(("count % 2 == 0", "count == 2"), "misread"), '''
def f(gloves):
    return len(gloves) == 2 * len(set(gloves))'''],
  ["What must be true for the count of each pattern?", "It must be even.", "Count the gloves of each pattern. If every count can be divided by 2, all gloves find a partner."],
  [[[4, 1, 4, 4, 1, 4]], [[2, 2, 3, 5]]], ["Four gloves with 4 and two with 1.", "3 and 5 are alone."],
  lambda: [[[1, 1]], [[1, 2]], [[3, 3, 3, 3]], [[3, 3, 3, 1]], [[1, 2, 1, 2]]] + [[(lambda a: random.sample(a + a, 2 * n))(ints(n, 1, 9))] for n in (3, 8, 30)] + [[ints(n, 1, 4)] for n in (6, 10, 40, 500)],
  ["2 <= len(gloves) <= 1000, an even number"], "O(n)", "O(n)")

E("minimum-number-of-moves-to-seat-everyone", "chairs-for-singers", "Chairs for the Singers", "greedy", "sort-then-pick",
  "Chairs stand along a line at the places `chairs`, and singers stand at the places `singers`. There are as many chairs as singers, and places can repeat. One move takes a singer one place to the left or right. Every singer needs their own chair. Return the smallest total number of moves.",
  '''
def f(chairs, singers):
    # From left to right, the first singer takes the first chair.
    return sum(abs(chair - singer) for chair, singer in zip(sorted(chairs), sorted(singers)))''', '''
def f(chairs, singers):
    # Moves across the gap between place x and x + 1.
    moves = 0
    for x in range(min(chairs + singers), max(chairs + singers)):
        moves += abs(sum(c <= x for c in chairs) - sum(s <= x for s in singers))
    return moves''',
  [(("sorted(singers)", "singers"), "wrong_order"), (("abs(chair - singer)", "(chair - singer)"), "misread")],
  ["Can it help if two singers cross?", "No. So the order from left to right stays.", "Sort both lists. Pair the first with the first, the second with the second, and so on. Add up the distances."],
  [[[9, 2, 5], [4, 4, 8]], [[3], [7]]], ["2 with 4, 5 with 4 and 9 with 8.", "One singer walks 4 places."],
  lambda: [[[1], [1]], [[1, 2], [2, 1]], [[5, 5], [1, 9]], [[2, 2, 6, 6], [1, 3, 2, 6]]] + [[ints(n, 1, 30), ints(n, 1, 30)] for n in (3, 5, 8, 20, 60)] + [[ints(100, 1, 100), ints(100, 1, 100)]],
  ["1 <= len(chairs) == len(singers) <= 100", "1 <= place <= 100"], "O(n log n)", "O(n)")

E("largest-positive-integer-that-exists-with-its-negative", "debt-and-credit-twin", "Debt and Credit Twins", "hashing", "hash-lookup",
  "`balances` holds account balances, never 0. Find the largest positive amount `k` for which both `k` and `-k` are in the list. Return `k`, or -1 if there is no such amount.",
  '''
def f(balances):
    known = set(balances)
    # Every match is positive or its twin is, so the largest value wins.
    return max((k for k in known if -k in known), default=-1)''', '''
def f(balances):
    return max([a for a in balances for b in balances if a > 0 and a + b == 0] or [-1])''',
  [(("if -k in known", "if k > 0"), "misread"), (("default=-1", "default=0"), "missed_empty")],
  ["For an amount k, what do you look for?", "Its twin -k. A set finds it in one step.", "Put all balances into a set. Among all values whose twin is also there, take the largest. If there is none, return -1."],
  [[[40, -15, 15, -60, 7, -7]], [[3, -4]]], ["Both 15 and 7 have a twin, and 15 is larger.", "No twins."],
  lambda: [[[1]], [[-1]], [[-1, 1]], [[1, 1]], [[-9, 9, -10, 11]]] + [[[x or 1 for x in ints(n, -m, m)]] for n, m in ((4, 5), (7, 8), (12, 20), (40, 60), (900, 1000))],
  ["1 <= len(balances) <= 1000", "-1000 <= balances[i] <= 1000, never 0"], "O(n)", "O(n)")

def staff(n):
    boss = [-1] + [r(0, i - 1) for i in range(1, n)]
    new = random.sample(range(n), n)
    out = [0] * n
    for i, b in enumerate(boss):
        out[new[i]] = -1 if b < 0 else new[b]
    return [n, new[0], out, ints(n, 0, 9)]

E("time-needed-to-inform-all-employees", "phone-tree-news", "News Through the Phone Tree", "trees", "tree-depth-first",
  "A club has `n` members, 0 to n - 1. `head` is the chair. `caller[i]` is the member who calls member i, and -1 for the chair. When member i knows the news, they need `minutes[i]` to call all the members below them, and these all know it at the end of that time. Return the number of minutes until everybody knows the news.",
  '''
def f(n, head, caller, minutes):
    calls = defaultdict(list)
    for member, boss in enumerate(caller):
        calls[boss].append(member)
    longest = 0
    stack = [(head, 0)]
    while stack:
        member, time = stack.pop()
        longest = max(longest, time)
        for other in calls[member]:
            stack.append((other, time + minutes[member]))
    return longest''', '''
def f(n, head, caller, minutes):
    def known(member):
        time = 0
        while caller[member] != -1:
            member = caller[member]
            time += minutes[member]
        return time
    return max(known(member) for member in range(n))''',
  [(("time + minutes[member]", "time + minutes[other]"), "misread"), (("    return longest", "    return sum(minutes)"), "misread")],
  ["When does one member hear the news?", "After the sum of the minutes of all members above them.", "Build a list of the members that each one calls. Walk down from the chair and carry the time. The largest time you meet is the answer. The minutes of members without anybody below do not count."],
  [[5, 2, [2, 2, -1, 0, 0], [3, 8, 4, 0, 0]], [1, 0, [-1], [6]]], ["Members 0 and 1 know it after 4 minutes, 3 and 4 after 7. Member 1 calls nobody.", "Nobody has to be called."],
  lambda: [[2, 0, [-1, 0], [5, 9]], [2, 1, [1, -1], [5, 9]], [3, 0, [-1, 0, 1], [1, 2, 4]], [3, 0, [-1, 0, 0], [7, 0, 0]]] + [staff(n) for n in (4, 6, 9, 15, 40, 90, 4000)],
  ["1 <= n <= 100000", "0 <= minutes[i] <= 1000"], "O(n)", "O(n)")

E("sorting-the-sentence", "shuffled-recipe-steps", "The Shuffled Sentence", "arrays", "one-pass",
  "A sentence of at most 9 words got mixed up. Before that, somebody wrote the place of each word at its end, as one digit from 1 on. So `soup3 hot2 The1` was `The hot soup`. Return the sentence in the right order and without the digits.",
  '''
def f(mixed):
    parts = mixed.split()
    right = [""] * len(parts)
    for part in parts:
        # The last character is the place, counted from 1.
        right[int(part[-1]) - 1] = part[:-1]
    return " ".join(right)''', '''
def f(mixed):
    return " ".join(part[:-1] for part in sorted(mixed.split(), key=lambda part: part[-1]))''',
  [(('" ".join(right)', '"".join(right)'), "wrong_return"), (("part[:-1]", "part"), "misread"), '''
def f(mixed):
    return " ".join(part[:-1] for part in sorted(mixed.split()))'''],
  ["Where does each word tell you its place?", "In its last character.", "Split the text at the spaces. Take the last character of each part as the place and put the rest of the word there. Join the words with spaces."],
  [["cup2 a4 One1 is3"], ["go1"]], ["The digits give the order One, cup, is, a.", "Only one word."],
  lambda: [["b2 a1"], ["a1 b2"], ["x1"]] + [[" ".join(random.sample([word(r(1, 6), "abcdeXY") + str(i + 1) for i in range(n)], n))] for n in (2, 3, 4, 5, 6, 7, 8, 9, 9)],
  ["1 to 9 words", "Only letters, one digit at the end of each word"], "O(n)", "O(n)")

E("teemo-attacking", "garden-sprinkler-time", "The Garden Sprinkler", "arrays", "intervals",
  "A sprinkler starts at the seconds in `starts`, in rising order. Each start makes the garden wet for exactly `duration` seconds. If it starts again while the garden is still wet, the time begins anew and does not add up. Return the total number of seconds in which the garden is wet.",
  '''
def f(starts, duration):
    if not starts:
        return 0
    total = 0
    for now, following in zip(starts, starts[1:]):
        # The next start cuts this time short.
        total += min(duration, following - now)
    return total + duration''', '''
def f(starts, duration):
    return len({s for start in starts for s in range(start, start + duration)})''',
  [(("min(duration, following - now)", "duration"), "misread"), (("total + duration", "total"), "off_by_one")],
  ["How long does one start count if the next one comes soon?", "Only until the next start.", "For each start add the smaller of two values: the duration and the time to the next start. The last start always counts in full."],
  [[[2, 5, 11], 4], [[1, 2], 1]], ["3 seconds, then 4, then 4.", "Two single seconds."],
  lambda: [[[], 5], [[5], 3], [[1, 1], 2], [[1, 9], 0], [[1, 2, 3, 4], 9], [[1, 5, 9], 4]] + [[sorted(ints(n, 0, 60)), r(1, 12)] for n in (3, 5, 9, 20, 60)] + [[sorted(ints(9000, 0, 10**6)), 60]],
  ["0 <= len(starts) <= 10000", "0 <= duration <= 10000000"], "O(n)", "O(1)")

E("minimum-cost-of-buying-candies-with-discount", "third-book-free", "Every Third Book Is Free", "greedy", "sort-then-pick",
  "In a book shop, for every two books you pay you may take a third one for free, if it costs at most as much as the cheaper of the two. You want all books with the prices in `prices`. Return the smallest amount that you must pay.",
  '''
def f(prices):
    total = 0
    for i, price in enumerate(sorted(prices, reverse=True)):
        # In groups of three, the cheapest one is free.
        if i % 3 != 2:
            total += price
    return total''', '''
def f(prices):
    left = sorted(prices)
    total = 0
    while left:
        total += left.pop()
        if left:
            total += left.pop()
        if left:
            left.pop()
    return total''',
  [(("sorted(prices, reverse=True)", "sorted(prices)"), "wrong_order"), (("i % 3 != 2", "i % 3 != 0"), "off_by_one")],
  ["Which books would you like to get for free?", "The most expensive ones that the rule allows.", "Sort from expensive to cheap. Pay two, take the third for free, pay the next two, and so on."],
  [[[12, 5, 9, 7, 3]], [[8, 8]]], ["Pay 12 and 9, take 7. Pay 5 and 3.", "Two books, nothing is free."],
  lambda: [[[4]], [[1, 2, 3]], [[5, 5, 5]], [[1, 1, 1, 9]], [[6, 5, 7, 9, 2, 2]]] + [[ints(n, 1, 60)] for n in (4, 7, 12, 40, 100)],
  ["1 <= len(prices) <= 100", "1 <= prices[i] <= 100"], "O(n log n)", "O(n)")

E("average-waiting-time", "pizza-oven-queue", "Waiting for the Pizza", "others", "simulation",
  "A pizza cook makes one pizza at a time, in the order in which the guests come. `guests` holds pairs `[arrival, time]`, sorted by arrival: when the guest comes and how long this pizza takes. The cook starts it when the guest is there and the pizza before is done. A guest waits from the arrival until the pizza is ready. Return the average waiting time, rounded to 5 decimals.",
  '''
def f(guests):
    ready = waiting = 0
    for arrival, time in guests:
        # The cook is free, or the guest has to wait first.
        ready = max(ready, arrival) + time
        waiting += ready - arrival
    return round(waiting / len(guests), 5)''', '''
def f(guests):
    done = []
    for i in range(len(guests)):
        done.append(max(guests[j][0] + sum(t for _, t in guests[j:i + 1]) for j in range(i + 1)))
    return round(sum(end - arrival for end, (arrival, _) in zip(done, guests)) / len(guests), 5)''',
  [(("max(ready, arrival) + time", "ready + time"), "missed_empty"), (("max(ready, arrival) + time", "arrival + time"), "misread")],
  ["When can the cook start a pizza?", "At the later of two times: the arrival and the end of the pizza before.", "Carry the time at which the last pizza is ready. For each guest the new end is max(end, arrival) + time. Add up end minus arrival and divide by the number of guests."],
  [[[[1, 4], [3, 2], [10, 5]]], [[[0, 7]]]], ["The guests wait 4, 4 and 5 minutes.", "7 minutes."],
  lambda: [[[[5, 1]]], [[[1, 1], [1, 1], [1, 1]]], [[[1, 9], [2, 9]]], [[[1, 1], [50, 1]]]] + [[(lambda a: [[x, r(1, 9)] for x in a])(sorted(ints(n, 1, 5 * n)))] for n in (3, 5, 9, 20, 60)] + [[(lambda a: [[x, r(1, 90)] for x in a])(sorted(ints(5000, 1, 10**4)))]],
  ["1 <= len(guests) <= 100000", "1 <= arrival, time <= 10000"], "O(n)", "O(1)")

# ---------------------------------------------------------------- 8
E("richest-customer-wealth", "richest-pirate", "The Richest Pirate", "arrays", "matrix-walk",
  "Each row of `chests` belongs to one pirate and holds the gold in each of their chests. Return the total gold of the richest pirate.",
  '''
def f(chests):
    richest = 0
    for pirate in chests:
        richest = max(richest, sum(pirate))
    return richest''', '''
def f(chests):
    totals = [0] * len(chests)
    for i, row in enumerate(chests):
        for gold in row:
            totals[i] += gold
    return sorted(totals)[-1]''',
  [(("sum(pirate)", "max(pirate)"), "misread"), '''
def f(chests):
    return max(map(sum, zip(*chests)))'''],
  ["What do you need for each pirate?", "The sum of one row.", "Go through the rows, add up each one and keep the largest sum."],
  [[[[4, 9, 1], [8, 8, 0]]], [[[5], [3]]]], ["14 against 16.", "One chest each."],
  lambda: [[[[1]]], [[[1, 2, 3]]], [[[1], [9], [4]]], [[[7, 7], [7, 7]]], [[[9, 0, 0], [4, 4, 4]]]] + [[grid(n, m, 1, 100)] for n, m in ((3, 4), (5, 2), (2, 9), (12, 12), (50, 50))],
  ["1 <= rows, columns <= 50", "1 <= gold <= 100"], "O(rows * columns)", "O(1)")

def turned(a):
    a = sorted(a)
    k = r(0, len(a) - 1)
    return a[k:] + a[:k]

E("find-minimum-in-rotated-sorted-array-ii", "turned-price-wheel", "The Turned Price Wheel", "binary-search", "binary-search",
  "A wheel holds prices sorted from low to high, and prices can repeat. Somebody turned it, so the list may now start in the middle: a part from the end stands at the front. Return the lowest price. Try to look at as few prices as possible.",
  '''
def f(prices):
    low, high = 0, len(prices) - 1
    while low < high:
        middle = (low + high) // 2
        if prices[middle] > prices[high]:
            low = middle + 1
        elif prices[middle] < prices[high]:
            high = middle
        else:
            # Equal: we cannot tell the side, but one copy is enough.
            high -= 1
    return prices[low]''', '''
def f(prices):
    return next((b for a, b in zip(prices, prices[1:]) if b < a), prices[0])''',
  [(("        else:\n            # Equal: we cannot tell the side, but one copy is enough.\n            high -= 1", "        else:\n            high = middle"), "wrong_duplicates"), (("prices[middle] > prices[high]", "prices[middle] > prices[low]"), "misread")],
  ["Compare the middle price with the last one. What does it tell you?", "If it is larger, the lowest price is on the right. If it is smaller, it is in the middle or on the left.", "Halve the range with this rule. If both prices are equal, you cannot know the side. Then drop only the last price, because the middle still holds the same value."],
  [[[6, 8, 8, 2, 4, 6]], [[5, 5, 5]]], ["The wheel starts again at 2.", "All prices are equal."],
  lambda: [[[1]], [[2, 1]], [[1, 2]], [[3, 3, 1, 3]], [[3, 1, 3, 3, 3]], [[2, 2, 2, 0, 1]], [[1, 1, 1, 0, 1]], [[10, 1, 10, 10, 10]]] + [[turned(ints(n, 1, m))] for n, m in ((5, 4), (9, 5), (20, 9), (60, 20), (9000, 700))],
  ["1 <= len(prices) <= 10000"], "O(log n), O(n) if most prices are equal", "O(1)")

def pre(values):
    if not values: return []
    v = values[0]
    return [v] + pre([x for x in values if x < v]) + pre([x for x in values if x > v])

E("construct-binary-search-tree-from-preorder-traversal", "replant-family-tree", "Plant the Tree Again", "trees", "search-tree-order",
  "Before a storm, somebody read a binary search tree in this order: first the node, then everything on its left, then everything on its right. All values are different. Build the tree again from the list `readings` and return its root.",
  '''
def f(readings):
    i = 0
    def build(limit):
        nonlocal i
        # A value above the limit belongs further up.
        if i == len(readings) or readings[i] > limit:
            return None
        node = TreeNode(readings[i])
        i += 1
        node.left = build(node.val)
        node.right = build(limit)
        return node
    return build(inf)''', '''
def f(readings):
    root = TreeNode(readings[0])
    for value in readings[1:]:
        node = root
        while True:
            side = "left" if value < node.val else "right"
            if not getattr(node, side):
                setattr(node, side, TreeNode(value))
                break
            node = getattr(node, side)
    return root''',
  [(("build(node.val)\n        node.right = build(limit)", "build(limit)\n        node.right = build(node.val)"), "wrong_order")],
  ["The first value is the root. Where do the values of the left side end?", "At the first value that is larger than the root.", "Read the list once and give every call an upper limit. If the next value is above the limit, there is no node here. Otherwise take it, build the left side with this value as the limit and the right side with the old limit."],
  [[[9, 4, 2, 6, 12]], [[3, 5]]], ["4 and 12 are the children of 9, 2 and 6 those of 4.", "5 is on the right."],
  lambda: [[[1]], [[2, 1]], [[2, 1, 3]], [[3, 2, 1]], [[1, 2, 3]]] + [[pre(random.sample(range(1, 200), n))] for n in (4, 6, 9, 15, 40, 100)],
  ["1 <= len(readings) <= 100", "All values are different"], "O(n)", "O(height)", nodes_out=True, kinds=[None])

E("n-repeated-element-in-size-2n-array", "repeating-guest", "The Guest Who Always Comes", "hashing", "hash-lookup",
  "A club noted 2n visits in `visits`. Exactly n + 1 different guests were there, and one of them came n times. All others came once. Return the number of the guest who came n times.",
  '''
def f(visits):
    seen = set()
    for guest in visits:
        # Only one guest can appear a second time.
        if guest in seen:
            return guest
        seen.add(guest)''', '''
def f(visits):
    return (sum(visits) - sum(set(visits))) // (len(visits) // 2 - 1)''',
  ['''
def f(visits):
    return max(visits)''', '''
def f(visits):
    return next(a for a, b in zip(visits, visits[1:]) if a == b) if any(a == b for a, b in zip(visits, visits[1:])) else visits[0]'''],
  ["How many guests can appear more than once?", "Only the one you look for.", "Walk through the visits and keep a set. The first guest who is already in the set is the answer."],
  [[[8, 3, 5, 3]], [[1, 6, 9, 6, 2, 6]]], ["3 came twice.", "6 came three times."],
  lambda: [[[1, 1, 2, 3]], [[2, 1, 3, 1]], [[9, 5, 5, 1]], [[4, 0, 4, 7]]] + [[(lambda a: random.sample(a + [a[0]] * (n - 1), 2 * n))(random.sample(range(9 * n), n + 1))] for n in (3, 4, 6, 10, 30, 2000)],
  ["4 <= len(visits) <= 10000, an even number"], "O(n)", "O(n)")

E("make-the-string-great", "grumpy-neighbours-text", "Letters That Cannot Stand Each Other", "stack", "matching-stack",
  "In a text, two neighbours quarrel if they are the same letter, one in upper case and one in lower case, like `aA` or `Aa`. Both then leave, and the letters around them become neighbours. Repeat this until nobody quarrels. Return the text that is left. The order of the steps does not matter.",
  '''
def f(text):
    stack = []
    for letter in text:
        # swapcase turns a into A and A into a.
        if stack and stack[-1] == letter.swapcase():
            stack.pop()
        else:
            stack.append(letter)
    return "".join(stack)''', '''
def f(text):
    pairs = [a + b for x in "abcdefghijklmnopqrstuvwxyz" for a, b in ((x, x.upper()), (x.upper(), x))]
    while any(pair in text for pair in pairs):
        for pair in pairs:
            text = text.replace(pair, "")
    return text''',
  [(("stack[-1] == letter.swapcase()", "stack[-1].lower() == letter.lower()"), "misread"), '''
def f(text):
    out, i = "", 0
    while i < len(text):
        if text[i:i + 2].swapcase()[::-1] == text[i:i + 2] and len(text[i:i + 2]) == 2 and text[i] != text[i + 1]:
            i += 2
        else:
            out += text[i]
            i += 1
    return out'''],
  ["When two letters leave, who meets next?", "The letter before them and the letter after them. A stack always knows the letter before.", "Put letters on a stack. If the new letter quarrels with the top, remove the top and do not add the new one. What is left on the stack is the answer."],
  [["kbBKat"], ["aabb"]], ["bB leaves, then k and K meet and leave.", "Equal case does not quarrel."],
  lambda: [["a"], ["aA"], ["Aa"], ["aAa"], ["abBA"], ["AAaa"]] + [[word(n, "abAB")] for n in (5, 9, 15, 40, 100)],
  ["1 <= len(text) <= 100"], "O(n)", "O(n)")

E("reverse-prefix-of-word", "mirror-to-the-letter", "Turn the Start Round", "two-pointers", "opposite-ends",
  "Take the part of `text` from its start to the first `letter`, including this letter, and reverse it. The rest stays as it is. If the letter does not appear, return the text unchanged.",
  '''
def f(text, letter):
    end = text.find(letter)
    # find gives -1 without a match, and then nothing is reversed.
    return text[:end + 1][::-1] + text[end + 1:]''', '''
def f(text, letter):
    if letter not in text:
        return text
    chars = list(text)
    left, right = 0, chars.index(letter)
    while left < right:
        chars[left], chars[right] = chars[right], chars[left]
        left, right = left + 1, right - 1
    return "".join(chars)''',
  [(("text.find(letter)", "text.rfind(letter)"), "misread"), (("text[:end + 1][::-1] + text[end + 1:]", "text[:end][::-1] + text[end:]"), "off_by_one")],
  ["Where does the part end that you have to turn round?", "At the first place of the letter, which find gives you.", "Look for the letter. Reverse everything up to and including it with a slice and add the rest."],
  [["window", "d"], ["plum", "z"]], ["wind becomes dniw.", "There is no z."],
  lambda: [["a", "a"], ["a", "b"], ["ab", "a"], ["ab", "b"], ["abcb", "b"]] + [[word(n, "abcd"), random.choice("abcd")] for n in (4, 7, 12, 40, 250)],
  ["1 <= len(text) <= 250"], "O(n)", "O(n)")

E("longest-continuous-increasing-subsequence", "warming-days-streak", "The Longest Warming Streak", "arrays", "one-pass",
  "`temperatures` holds one value per day. Return the length of the longest row of days without a gap in which every day is warmer than the day before. A single day has length 1.",
  '''
def f(temperatures):
    longest = streak = 1
    for before, today in zip(temperatures, temperatures[1:]):
        streak = streak + 1 if today > before else 1
        longest = max(longest, streak)
    return longest''', '''
def f(temperatures):
    n = len(temperatures)
    return max(j - i for i in range(n) for j in range(i + 1, n + 1) if all(temperatures[k] < temperatures[k + 1] for k in range(i, j - 1)))''',
  [(("today > before", "today >= before"), "off_by_one"), (("else 1\n", "else streak\n"), "misread")],
  ["When does a streak end?", "When a day is not warmer than the one before.", "Carry the length of the current streak. If today is warmer, add 1, otherwise start again with 1. Keep the largest value."],
  [[[14, 17, 21, 19, 20]], [[9, 9, 9]]], ["14, 17, 21.", "Equal is not warmer."],
  lambda: [[[5]], [[1, 2]], [[2, 1]], [[1, 2, 2, 3, 4, 5]], [[5, 4, 3]]] + [[ints(n, 0, 20)] for n in (5, 9, 15, 40)] + [[list(range(9000))]],
  ["1 <= len(temperatures) <= 10000"], "O(n)", "O(1)")

E("reverse-only-letters", "letters-swap-seats", "Only the Letters Change Seats", "two-pointers", "opposite-ends",
  "Reverse the order of the letters in `text`. All other characters, such as digits, dashes and spaces, stay exactly where they are. Return the new text.",
  '''
def f(text):
    chars = list(text)
    left, right = 0, len(chars) - 1
    while left < right:
        if not chars[left].isalpha():
            left += 1
        elif not chars[right].isalpha():
            right -= 1
        else:
            chars[left], chars[right] = chars[right], chars[left]
            left += 1
            right -= 1
    return "".join(chars)''', '''
def f(text):
    letters = [c for c in text if c.isalpha()]
    return "".join(letters.pop() if c.isalpha() else c for c in text)''',
  ['''
def f(text):
    return text[::-1]''', (("            left += 1\n            right -= 1\n    return", "            left += 1\n    return"), "pointer_not_moved")],
  ["How do you find the two letters that change places?", "Let two pointers start at both ends and skip everything that is no letter.", "Move the left pointer over non-letters, then the right one. When both stand on letters, swap them and move both inwards."],
  [["b2-de!"], ["7-7"]], ["b, d, e become e, d, b.", "There are no letters."],
  lambda: [["a"], ["ab"], ["a-b"], ["-a-"], ["ab-cd"], ["1a2b3c"]] + [[word(n, "abcXY-1 ")] for n in (5, 9, 20, 60, 100)],
  ["1 <= len(text) <= 100", "Only English letters count as letters"], "O(n)", "O(n)")

E("minimum-distance-between-bst-nodes", "closest-house-numbers", "The Two Closest Values", "trees", "search-tree-order",
  "A binary search tree holds different numbers. Return the smallest difference between any two of them.",
  '''
def f(root):
    smallest, before = inf, None
    def visit(node):
        nonlocal smallest, before
        if node:
            visit(node.left)
            # In sorted order, the closest value is the one just before.
            if before is not None:
                smallest = min(smallest, node.val - before)
            before = node.val
            visit(node.right)
    visit(root)
    return smallest''', '''
def f(root):
    values, queue = [], [root]
    for node in queue:
        if node:
            values.append(node.val)
            queue += [node.left, node.right]
    return min(abs(a - b) for a, b in combinations(values, 2))''',
  ['''
def f(root):
    best = inf
    stack = [root]
    while stack:
        node = stack.pop()
        for child in (node.left, node.right):
            if child:
                best = min(best, abs(node.val - child.val))
                stack.append(child)
    return best''', (("if before is not None:", "if before:"), "python_slip")],
  ["Do the two closest numbers always stand directly above each other in the tree?", "No. But in sorted order they are neighbours.", "Visit left side, node, right side: this gives the values in rising order. Compare each value with the one before and keep the smallest difference."],
  [[[50, 20, 80, 10, 48]], [[1, None, 7]]], ["48 and 50 differ by 2, although 20 stands between them.", "Only one pair."],
  lambda: [[[2, 1]], [[0, None, 1]], [[1, 0, 48, None, None, 12, 49]], [[90, 69, None, 49, 89, None, 52]], [[5, 0, 90]]] + [[bst(random.sample(range(0, 8 * n), n))] for n in (4, 7, 12, 30, 90)],
  ["2 <= number of nodes <= 100", "0 <= value <= 100000"], "O(n)", "O(height)", kinds=T)

E("maximum-sum-of-distinct-subarrays-with-length-k", "varied-menu-week", "The Varied Menu", "sliding-window", "fixed-window",
  "A canteen plans one meal per day, and `points[i]` is the score of the meal on day i. Equal scores mean the same meal. Choose `k` days in a row on which no meal repeats. Return the largest total score of such days, or 0 if there are none.",
  '''
def f(points, k):
    count = defaultdict(int)
    total = best = 0
    for i, value in enumerate(points):
        count[value] += 1
        total += value
        if i >= k:
            old = points[i - k]
            count[old] -= 1
            total -= old
            if count[old] == 0:
                del count[old]
        # k different meals in the window mean no repeat.
        if len(count) == k:
            best = max(best, total)
    return best''', '''
def f(points, k):
    windows = (points[i:i + k] for i in range(len(points) - k + 1))
    return max((sum(w) for w in windows if len(set(w)) == k), default=0)''',
  [(("            if count[old] == 0:\n                del count[old]\n", ""), "wrong_structure"), (("len(count) == k", "i >= k - 1"), "misread")],
  ["What changes when the window moves one day?", "One meal comes in, one goes out. Keep a sum and a count for each meal.", "Slide a window of k days. Add the new value, take off the old one and delete a meal whose count is 0. If the number of different meals is k, compare the sum with the best one."],
  [[[4, 7, 4, 9, 2, 9], 3], [[5, 5, 5], 2]], ["7 + 4 + 9 = 20 has no repeat.", "Every pair repeats."],
  lambda: [[[3], 1], [[1, 2], 2], [[1, 1], 1], [[9, 9, 1, 2], 2], [[1, 2, 1, 2], 3]] + [[ints(n, 1, m), k] for n, m, k in ((6, 5, 3), (10, 6, 3), (20, 9, 4), (60, 30, 5), (9000, 4000, 60))],
  ["1 <= k <= len(points) <= 100000"], "O(n)", "O(k)")

E("rectangle-area", "two-picnic-blankets", "Two Picnic Blankets", "others", "number-theory",
  "Two picnic blankets lie on a lawn. The first has its lower left corner at `(ax1, ay1)` and its upper right corner at `(ax2, ay2)`, the second at `(bx1, by1)` and `(bx2, by2)`. They may overlap. Return the area of the lawn that is covered.",
  '''
def f(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2):
    first = (ax2 - ax1) * (ay2 - ay1)
    second = (bx2 - bx1) * (by2 - by1)
    # A negative width or height means that they do not touch.
    width = max(0, min(ax2, bx2) - max(ax1, bx1))
    height = max(0, min(ay2, by2) - max(ay1, by1))
    return first + second - width * height''', '''
def f(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2):
    xs, ys = sorted({ax1, ax2, bx1, bx2}), sorted({ay1, ay2, by1, by2})
    total = 0
    for x, x2 in zip(xs, xs[1:]):
        for y, y2 in zip(ys, ys[1:]):
            if ax1 <= x < ax2 and ay1 <= y < ay2 or bx1 <= x < bx2 and by1 <= y < by2:
                total += (x2 - x) * (y2 - y)
    return total''',
  [(("max(0, min(ax2, bx2) - max(ax1, bx1))", "min(ax2, bx2) - max(ax1, bx1)"), "missed_empty"), ((" - width * height", ""), "misread")],
  ["What do you count twice if you add both areas?", "The part where they overlap.", "Work out both areas. The overlap goes from the larger left side to the smaller right side, and the same for the height. If one of these is negative, there is no overlap. Subtract the overlap once."],
  [[0, 0, 4, 3, 2, 1, 6, 5], [0, 0, 1, 1, 3, 3, 4, 4]], ["12 + 16 - 4 = 24.", "They do not touch: 1 + 1."],
  lambda: [[0, 0, 2, 2, 0, 0, 2, 2], [0, 0, 2, 2, 2, 0, 4, 2], [0, 0, 0, 0, -1, -1, 1, 1], [-2, -2, 2, 2, -1, -1, 1, 1], [0, 0, 5, 1, 2, 3, 4, 9]] + [(lambda a, b, c, d: [a[0], b[0], a[1], b[1], c[0], d[0], c[1], d[1]])(*(sorted(ints(2, -20, 20)) for _ in range(4))) for _ in range(8)],
  ["-10000 <= every coordinate <= 10000", "ax1 <= ax2, ay1 <= ay2, bx1 <= bx2, by1 <= by2"], "O(1)", "O(1)")

E("binary-tree-pruning", "cut-dry-branches", "Cut the Dry Branches", "trees", "tree-depth-first",
  "In a binary tree, 1 is a branch with leaves and 0 is a dry one. Remove every part of the tree that has no 1 in it: if a node and everything below it is 0, it goes. Return the root of what is left, or an empty tree.",
  '''
def f(root):
    if not root:
        return None
    # Clean below first, so that we know what is left.
    root.left = f(root.left)
    root.right = f(root.right)
    if root.val == 0 and not root.left and not root.right:
        return None
    return root''', '''
def f(root):
    def ones(node):
        return node.val + ones(node.left) + ones(node.right) if node else 0
    top = TreeNode(1, root)
    stack = [top]
    while stack:
        node = stack.pop()
        if not ones(node.left):
            node.left = None
        if not ones(node.right):
            node.right = None
        stack += [child for child in (node.left, node.right) if child]
    return top.left''',
  [(("root.val == 0 and not root.left and not root.right", "root.val == 0"), "misread"), '''
def f(root):
    if not root or root.val == 0 and not root.left and not root.right:
        return None
    root.left = f(root.left)
    root.right = f(root.right)
    return root'''],
  ["Can you decide about a node before you know what is below it?", "No. So go to the children first.", "Clean the left and the right side. Then a node can go if it is 0 and has no children left. Return None in this case, otherwise the node."],
  [[[1, 0, 1, 0, 0, 0, 1]], [[0, 0, 0]]], ["The left side and one 0 on the right have no 1.", "Nothing is left."],
  lambda: [[[1]], [[0]], [[0, None, 1]], [[0, 0, None, 0, 1]], [[1, 0, 0, 0, 0]]] + [[tree(n, 0, 1)] for n in (5, 8, 12, 25, 60, 150)],
  ["1 <= number of nodes <= 200", "Every value is 0 or 1"], "O(n)", "O(height)", kinds=T, nodes_out=True)

E("count-servers-that-communicate", "chatting-campers", "Campers Who Can Chat", "arrays", "matrix-walk",
  "A campsite is a grid. `camp[i][j]` is 1 if a tent stands there and 0 if not. Two campers can chat if their tents are in the same row or the same column, at any distance. Return the number of tents that can chat with at least one other tent.",
  '''
def f(camp):
    rows = [sum(row) for row in camp]
    columns = [sum(column) for column in zip(*camp)]
    chatting = 0
    for i, row in enumerate(camp):
        for j, tent in enumerate(row):
            # Each count includes the tent itself.
            if tent and (rows[i] > 1 or columns[j] > 1):
                chatting += 1
    return chatting''', '''
def f(camp):
    tents = [(i, j) for i, row in enumerate(camp) for j, t in enumerate(row) if t]
    return sum(any((a == c) != (b == d) for c, d in tents) for a, b in tents)''',
  [(("rows[i] > 1 or columns[j] > 1", "rows[i] > 1 and columns[j] > 1"), "misread"), (("if tent and (rows[i] > 1 or columns[j] > 1)", "if tent and (rows[i] or columns[j])"), "off_by_one")],
  ["What do you have to know about the row and the column of a tent?", "Only how many tents stand in them.", "Count the tents of each row and each column first. Then a tent can chat if its row or its column has more than one."],
  [[[[1, 0, 1], [0, 1, 0], [0, 0, 0]]], [[[1, 0], [0, 1]]]], ["The two tents in the first row.", "They share no row and no column."],
  lambda: [[[[0]]], [[[1]]], [[[1, 1]]], [[[1], [1]]], [[[1, 0], [1, 1]]]] + [[[[int(random.random() < p) for _ in range(m)] for _ in range(n)]] for n, m, p in ((3, 4, .3), (5, 5, .25), (6, 3, .3), (12, 12, .1), (60, 60, .02), (100, 100, .3))],
  ["1 <= rows, columns <= 250"], "O(rows * columns)", "O(rows + columns)")

E("word-subsets", "letter-set-kits", "Words That Hold All Kits", "hashing", "counting",
  "Each word in `kits` is a bag of letters. A word from `words` holds a kit if it has every letter of the kit at least as often as the kit. Return all entries of `words` that hold every single kit, in the order of the list. The kits are checked one by one, so they may share letters.",
  '''
def f(words, kits):
    # For each letter, only the kit that needs it most counts.
    need = Counter()
    for kit in kits:
        need |= Counter(kit)
    result = []
    for text in words:
        have = Counter(text)
        if all(have[letter] >= count for letter, count in need.items()):
            result.append(text)
    return result''', '''
def f(words, kits):
    return [text for text in words if all(text.count(c) >= kit.count(c) for kit in kits for c in kit)]''',
  [(("need |= Counter(kit)", "need += Counter(kit)"), "misread"), '''
def f(words, kits):
    return [text for text in words if all(set(kit) <= set(text) for kit in kits)]'''],
  ["Two kits need the letter e once each. How many e must a word have?", "Only one. For each letter the largest need counts.", "Join all kits into one need: for each letter the maximum over the kits. Then compare every word with this single need."],
  [[["pepper", "paper", "grape"], ["pe", "pp"]], [["sun"], ["m"]]], ["pepper and paper have an e and two p, grape has only one p.", "sun has no m."],
  lambda: [[["a"], ["a"]], [["a"], ["aa"]], [["aa", "ab"], ["a", "b"]], [["abc", "bca"], ["c", "ab"]]] + [[words(n, 7, "abcd"), words(m, 2, "abcd")] for n, m in ((4, 2), (6, 2), (10, 2), (25, 1), (60, 2))] + [[words(2000, 10, "abcdef"), words(200, 3, "abc")]],
  ["1 <= len(words), len(kits) <= 10000", "1 <= len(each word) <= 10"], "O(total length)", "O(1)")

E("count-number-of-maximum-bitwise-or-subsets", "all-lights-on-switches", "Switches for the Brightest Room", "backtracking", "choose-or-skip",
  "Each number in `switches` turns on a set of lamps, one for every 1 in its binary form. With several switches, a lamp is on if any of them turns it on (bitwise OR). Return how many choices of one or more switches turn on as many lamps as all switches together. Two choices differ if they use switches at different places.",
  '''
def f(switches):
    goal = 0
    for switch in switches:
        goal |= switch
    def count(i, lamps):
        if i == len(switches):
            return int(lamps == goal)
        # Skip this switch, or use it.
        return count(i + 1, lamps) + count(i + 1, lamps | switches[i])
    return count(0, 0)''', '''
def f(switches):
    ways = Counter({0: 1})
    for switch in switches:
        for lamps, n in list(ways.items()):
            ways[lamps | switch] += n
    return ways[max(ways)]''',
  [(("count(i + 1, lamps | switches[i])", "count(i + 1, lamps ^ switches[i])"), "misread"), (("goal |= switch", "goal = max(goal, switch)"), "misread")],
  ["Which lamps can be on at most?", "Those that are on with all switches together.", "Work out the OR of all switches. Then try both choices for every switch, take it or skip it, and count the choices that reach this value."],
  [[[1, 4, 5]], [[2, 2]]], ["5 alone, 1 with 4, 1 with 5, 4 with 5, and all three.", "Either one or both."],
  lambda: [[[1]], [[1, 2]], [[7, 1, 2]], [[3, 1]], [[3, 2, 1, 5]]] + [[ints(n, 1, m)] for n, m in ((4, 7), (6, 15), (8, 30), (10, 60), (14, 999))],
  ["1 <= len(switches) <= 16", "1 <= switches[i] <= 100000"], "O(2 to the power of n)", "O(n)")

E("sum-of-digits-of-string-after-convert", "secret-letter-number", "The Secret Number of a Word", "others", "simulation",
  "Replace each letter of `text` by its place in the alphabet: a is 1, b is 2 and z is 26. Write these numbers one after the other as one long number. Then replace the number by the sum of its digits, `k` times in total. Return the result.",
  '''
def f(text, k):
    digits = "".join(str(ord(letter) - ord("a") + 1) for letter in text)
    for _ in range(k):
        digits = str(sum(int(digit) for digit in digits))
    return int(digits)''', '''
def f(text, k):
    total = 0
    for letter in text:
        tens, ones = divmod(ord(letter) - 96, 10)
        total += tens + ones
    for _ in range(k - 1):
        new = 0
        while total:
            new += total % 10
            total //= 10
        total = new
    return total''',
  [(("range(k)", "range(k - 1)"), "off_by_one"), (('ord("a") + 1', 'ord("a")'), "off_by_one"), '''
def f(text, k):
    number = sum(ord(c) - 96 for c in text)
    for _ in range(k - 1):
        number = sum(map(int, str(number)))
    return number'''],
  ["The letter t is 20. What does it add to the first digit sum?", "2 + 0, because the number is written as digits.", "Turn every letter into its number and join them as text. Then repeat k times: add the digits and turn the sum into text again."],
  [["tea", 1], ["zoo", 2]], ["20, 5 and 1 give the digits 2 0 5 1.", "26, 15, 15 give 20 first and then 2."],
  lambda: [["a", 1], ["z", 1], ["z", 2], ["j", 5], ["abc", 1], ["zzz", 3]] + [[word(n, "abcdefghijklmnopqrstuvwxyz"), r(1, 4)] for n in (3, 6, 12, 40, 100)],
  ["1 <= len(text) <= 100, only lower-case letters", "1 <= k <= 10"], "O(n)", "O(n)")

E("append-characters-to-string-to-make-subsequence", "finish-the-necklace", "Finish the Necklace", "two-pointers", "same-direction",
  "The letters of `have` hang on a string. You want to find the word `want` in it: its letters in the right order, with other letters allowed in between. You may only add letters at the end. Return the smallest number of letters that you must add.",
  '''
def f(have, want):
    found = 0
    for letter in have:
        if found < len(want) and letter == want[found]:
            found += 1
    # Whatever is not found yet has to be added.
    return len(want) - found''', '''
def f(have, want):
    for size in range(len(want), -1, -1):
        letters = iter(have)
        if all(c in letters for c in want[:size]):
            return len(want) - size''',
  [(("found < len(want) and ", ""), "missed_empty"), (("len(want) - found", "found"), "wrong_return")],
  ["Which letters of the wanted word can you already find?", "Match them from the start, as early as possible.", "Walk through have with a pointer into want. Each time the letters are equal, move the pointer. What the pointer has not passed at the end must be added."],
  [["cabinet", "canoe"], ["sun", "sun"]], ["c, a and n are found, o and e are added.", "Nothing is missing."],
  lambda: [["a", "a"], ["a", "b"], ["b", "ab"], ["aaa", "aa"], ["abc", "cba"]] + [[word(n, "abc"), word(m, "abc")] for n, m in ((5, 4), (8, 6), (15, 9), (40, 25), (90, 30), (9000, 5000))],
  ["1 <= len(have), len(want) <= 100000"], "O(n + m)", "O(1)")
