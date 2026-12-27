"""The questions that were still missing from Blind 75 and NeetCode 150, in our own words.
Some of them ask for a class or for shared nodes on other sites. Here the same idea is a function on plain lists."""
import random
r = random.randint
P = []
def E(id, title, topic, method, level, slug, statement, solution, second, wrong, hints, shown, whys, more, limits, time, space, **k):
    P.append(dict(id=id, title=title, topic=topic, method=method, level=level, leetcode=slug, statement=statement, solution=solution, second=second,
                  wrong=wrong, hints=hints, shown=shown, whys=whys, more=more, limits=limits, time=time, space=space, **k))
def ints(n, a, b): return [r(a, b) for _ in range(n)]
def word(n, letters="abc"): return "".join(random.choice(letters) for _ in range(n))
def packed(words): return "".join(f"{len(w)}#{w}" for w in words)

E("luggage-tape", "Luggage Tape", "arrays", "same-direction", "medium", "encode-and-decode-strings",
  "A machine prints many labels on one long tape. Before each label it prints the label's length and a `#`. So the labels `cat` and `a#1` become `3#cat3#a#1`. A label can hold any characters, also digits and `#`, and it can be empty. Given the `tape`, return the list of labels.",
  '''
def luggage_tape(tape):
    labels = []
    i = 0
    while i < len(tape):
        # The first # after position i ends the length.
        mark = tape.index("#", i)
        size = int(tape[i:mark])
        labels.append(tape[mark + 1:mark + 1 + size])
        i = mark + 1 + size
    return labels''', '''
def luggage_tape(tape):
    labels, digits = [], ""
    letters = iter(tape)
    for c in letters:
        if c == "#":
            labels.append("".join(next(letters) for _ in range(int(digits))))
            digits = ""
        else:
            digits += c
    return labels''',
  [('''
def luggage_tape(tape):
    return [part.rstrip("0123456789") for part in tape.split("#")[1:]]''', "misread"), (("i = mark + 1 + size", "i = mark + size"), "off_by_one")],
  ["If a label holds a # itself, how do you know where it ends?", "The length tells you how far to jump. Never search inside a label.", "Read the digits up to the next #. Take exactly that many characters as the label. Go on right behind it. Because you jump over the label, it may hold any characters. Packing works the other way round: write the length, a # and the label."],
  [["3#cat3#a#1"], ["0#2#hi"]], ["The second label is a#1.", "The first label is empty."],
  lambda: [[""], ["0#"], ["1##"], ["12#abcdefghijkl"]] + [[packed([word(r(0, 12), "ab#12") for _ in range(n)])] for n in (2, 3, 5, 9, 30, 90)] + [[packed([word(r(0, 200), "abc#3") for _ in range(300)])]],
  ["0 <= len(tape) <= 40000", "The tape is always correct"], "O(n)", "O(n)")

E("museum-arrows", "Museum Arrows", "linked-list", "fast-and-slow", "easy", "linked-list-cycle",
  "In a museum each room has at most one arrow. It points to a room, possibly the same one. `arrows[i]` is the room that the arrow in room i points to, or -1 if there is none. You start in room 0 and follow the arrows. Return True if you walk for ever, and False if you come to a room without an arrow. With no rooms, return False. Try it without a list or set of visited rooms.",
  '''
def museum_arrows(arrows):
    if not arrows:
        return False
    slow = fast = 0
    while arrows[fast] != -1 and arrows[arrows[fast]] != -1:
        slow = arrows[slow]
        fast = arrows[arrows[fast]]
        # In a loop the fast walker catches up with the slow one.
        if slow == fast:
            return True
    return False''', '''
def museum_arrows(arrows):
    room, seen = 0 if arrows else -1, set()
    while room != -1 and room not in seen:
        seen.add(room)
        room = arrows[room]
    return room != -1''',
  [('''
def museum_arrows(arrows):
    return -1 not in arrows''', "misread"), (("    if not arrows:\n        return False\n", ""), "missed_empty")],
  ["Two people walk round a track at different speeds. What happens in the end?", "Send one walker one room at a time and another two rooms at a time.", "If the fast walker reaches a room without an arrow, there is an end. If there is a loop, both walkers end up in it, and the gap between them shrinks by one in every step until they meet."],
  [[[1, 2, 3, 1]], [[2, 0, -1]]], ["Rooms 1, 2 and 3 form a loop.", "From room 0 you reach room 2, which has no arrow."],
  lambda: [[[]], [[-1]], [[0]], [[1, 0]], [[1, -1, 2]], [[1, 2, -1, 3]]] + [[(lambda a: a if r(0, 1) else [v if random.random() < .8 else -1 for v in a])(ints(n, 0, n - 1))] for n in (3, 5, 8, 15, 40, 90)] + [[list(range(1, 20000)) + [-1]], [list(range(1, 20000)) + [12000]]],
  ["0 <= len(arrows) <= 20000"], "O(n)", "O(1)")

E("folded-family-tree", "Folded Family Tree", "trees", "tree-depth-first", "hard", "serialize-and-deserialize-binary-tree",
  "A binary tree was written as text. Each node is written before its children: first its number, then everything on its left, then everything on its right. A missing child is written as `#`. The parts are joined by commas. So a node 5 with only a left child 2 becomes `5,2,#,#,#`. Rebuild the tree from `text` and return its root. The text `#` is an empty tree.",
  '''
def folded_family_tree(text):
    parts = iter(text.split(","))

    def build():
        part = next(parts)
        if part == "#":
            return None
        node = TreeNode(int(part))
        # The left side is written completely before the right side begins.
        node.left = build()
        node.right = build()
        return node

    return build()''', '''
def folded_family_tree(text):
    stack = []
    for part in reversed(text.split(",")):
        if part == "#":
            stack.append(None)
        else:
            node = TreeNode(int(part))
            node.left, node.right = stack.pop(), stack.pop()
            stack.append(node)
    return stack[0]''',
  [(("        node.left = build()\n        node.right = build()", "        node.right = build()\n        node.left = build()"), "misread"), (("int(part)", "int(part[0])"), "misread")],
  ["The first number is the root. Where in the text does its right child begin?", "You do not have to find it. Read the parts one after another, and each call takes exactly what belongs to it.", "Write a function that reads one part. If it is #, it returns nothing. Otherwise it makes a node, calls itself for the left side and then for the right side. When the left call is done, the reading position is exactly at the start of the right side."],
  [["5,2,#,#,#"], ['8,4,#,6,#,#,9,#,#']], ["", ""],
  lambda: [["#"], ["1,#,#"], ["1,#,2,#,#"], ["-12,3,#,#,-4,#,#"]] + [[(lambda f: f(f, n))(lambda f, m: "#" if m <= 0 else (lambda left: f"{r(-99, 99)},{f(f, left)},{f(f, m - 1 - left)}")(r(0, m - 1)))] for n in (3, 4, 6, 9, 15, 30, 60, 90)] + [[(lambda f: f(f, 12))(lambda f, d: "#" if d == 0 else f"{r(0, 9)},{f(f, d - 1)},{f(f, d - 1)}")]],
  ["The tree has 0 to 4095 nodes and at most 100 levels", "The text is always correct"], "O(n)", "O(n)", nodes_out=True)

E("crossword-helper", "Crossword Helper", "others", "prefix-tree", "medium", "design-add-and-search-words-data-structure",
  "A helper for crosswords gets `steps`, a list of actions:\n\n- `[\"add\", word]` puts a word into the collection.\n- `[\"find\", pattern]` asks whether a word in the collection fits the pattern. A dot in the pattern fits any one letter, all other letters fit only themselves, and the whole word must fit.\n\nReturn the answers of all `find` steps in order, as True or False.",
  '''
def crossword_helper(steps):
    tree = {}

    def fits(node, pattern, i):
        if i == len(pattern):
            return "end" in node
        if pattern[i] != ".":
            return pattern[i] in node and fits(node[pattern[i]], pattern, i + 1)
        # A dot may be any letter, so try every branch.
        return any(fits(node[letter], pattern, i + 1) for letter in node if letter != "end")

    answers = []
    for action, text in steps:
        if action == "find":
            answers.append(fits(tree, text, 0))
        else:
            node = tree
            for letter in text:
                node = node.setdefault(letter, {})
            node["end"] = True
    return answers''', '''
def crossword_helper(steps):
    words, answers = [], []
    for action, text in steps:
        if action == "add":
            words.append(text)
        else:
            answers.append(any(len(w) == len(text) and all(p in (".", c) for p, c in zip(text, w)) for w in words))
    return answers''',
  [(('return "end" in node', "return True"), "misread"), (("return any(", "return all("), "misread")],
  ["How would you look up a word without dots, letter by letter?", "Store the words in a tree of letters. A dot means: go into every branch.", "Each node is a dictionary from a letter to the next node, with a mark where a word ends. To search, follow the letters. At a dot, try all branches and answer True if one of them works. At the end of the pattern the mark must be there."],
  [[[['add', 'sun'], ['add', 'fan'], ['find', 'fun'], ['find', 'f.n'], ['find', '..n'], ['find', 'su']]], [[["find", "a"]]]], ["su is only the beginning of a word.", "The collection is empty."],
  lambda: [[[["add", "a"], ["find", "."], ["find", ".."], ["find", "a"]]], [[["add", "ab"], ["find", "a"], ["add", "a"], ["find", "a"]]], [[["add", "abc"], ["find", "..d"], ["find", "c.."], ["find", "..."]]]] + [[[["add", word(r(1, 4))] if random.random() < .5 else ["find", word(r(1, 4), "abc.")] for _ in range(n)]] for n in (8, 12, 20, 40, 90, 200, 400)] + [[[["add", word(12, "abcdefgh")] for _ in range(4000)] + [["find", word(8, "abcdefgh") + "...."] for _ in range(4000)]]],
  ["1 <= len(steps) <= 8000", "Words have 1 to 12 small letters"], "O(length) without dots", "O(all letters)")

E("copy-the-club-map", "Copy the Club Map", "graphs", "breadth-first-search", "medium", "clone-graph",
  "`friends[i]` lists the friends of member i. Friendship goes both ways. You want your own copy of the part of the map that can be reached from member `start`. Give the members new numbers in the order in which you find them: `start` becomes 0, then come the friends of `start` in the order of their list, then the new friends of the first of them, and so on. Return the copy as a list: entry i holds the friends of new member i, as new numbers, in the order of the original list. Do not change `friends`.",
  '''
def copy_the_club_map(friends, start):
    # number links each old member to its copy, so nobody is copied twice.
    number = {start: 0}
    queue = deque([start])
    copy = []
    while queue:
        member = queue.popleft()
        for friend in friends[member]:
            if friend not in number:
                number[friend] = len(number)
                queue.append(friend)
        copy.append([number[friend] for friend in friends[member]])
    return copy''', '''
def copy_the_club_map(friends, start):
    order = [start]
    for member in order:
        order += [f for f in friends[member] if f not in order]
    return [[order.index(f) for f in friends[m]] for m in order]''',
  [('''
def copy_the_club_map(friends, start):
    return [row[:] for row in friends]''', "misread"), (("queue.popleft()", "queue.pop()"), "wrong_structure")],
  ["You meet a friend for the second time. How do you know that a copy already exists?", "Keep a dictionary from each old member to the new one.", "Start with the first member in a queue. Take one member out and look at its friends. A friend without a new number gets the next one and joins the queue. Then write down the row of this member with the new numbers. The dictionary also stops you from walking in circles."],
  [[[[1, 3], [0, 2], [1, 3], [0, 2]], 2], [[[], [2], [1]], 0]], ["Member 2 becomes 0, 1 stays 1, 3 becomes 2 and 0 becomes 3.", "Nobody else can be reached."],
  lambda: [[[[]], 0], [[[1], [0]], 1], [[[1, 2], [0, 2], [0, 1]], 1]] + [(lambda links: [[random.sample(sorted(s), len(s)) for s in links], r(0, n - 1)])((lambda g: ([(g[a].add(b), g[b].add(a)) for a, b in (random.sample(range(n), 2) for _ in range(m))], g)[1])([set() for _ in range(n)])) for n, m in ((3, 2), (4, 4), (6, 6), (9, 9), (15, 18), (40, 45), (80, 200))] + [[[[j for j in (i - 1, i + 1) if 0 <= j < 9000] for i in range(9000)], 4500]],
  ["1 <= len(friends) <= 9000"], "O(members + links)", "O(members)")

E("island-ferries", "Island Ferries", "graphs", "union-find", "medium", "number-of-connected-components-in-an-undirected-graph",
  "There are `n` islands, numbered from 0. Each entry `[a, b]` in `ferries` is a ferry that runs both ways between two islands. Islands belong to one group if you can travel between them, with changes if needed. Return the number of groups. An island without a ferry is a group of its own.",
  '''
def island_ferries(n, ferries):
    leader = list(range(n))

    def find(island):
        while leader[island] != island:
            # Shorten the way for the next search.
            leader[island] = leader[leader[island]]
            island = leader[island]
        return island

    groups = n
    for a, b in ferries:
        first, second = find(a), find(b)
        if first != second:
            leader[first] = second
            groups -= 1
    return groups''', '''
def island_ferries(n, ferries):
    left, groups = set(range(n)), 0
    near = defaultdict(list)
    for a, b in ferries:
        near[a].append(b)
        near[b].append(a)
    while left:
        todo = [left.pop()]
        groups += 1
        while todo:
            for other in near[todo.pop()]:
                if other in left:
                    left.remove(other)
                    todo.append(other)
    return groups''',
  [('''
def island_ferries(n, ferries):
    return n - len(ferries)''', "misread"), (("leader[first] = second", "leader[a] = b"), "misread")],
  ["At first every island is alone. What does each useful ferry do to the number of groups?", "A ferry between two different groups makes one of them. A ferry inside a group changes nothing.", "Give each group a leader. For each ferry find the leaders of both ends. If they differ, let one follow the other and count one group less."],
  [[5, [[0, 3], [3, 4], [1, 2]]], [3, []]], ["0 3 4 and 1 2.", ""],
  lambda: [[1, []], [2, [[0, 1]]], [4, [[0, 1], [1, 0], [2, 3]]], [4, [[0, 1], [2, 3], [1, 2], [0, 3]]]] + [[n, [random.sample(range(n), 2) for _ in range(m)]] for n, m in ((5, 3), (7, 5), (10, 8), (20, 15), (60, 40), (90, 100))] + [[9000, [[i, i + 1] for i in range(0, 8999) if i % 7]]],
  ["1 <= n <= 9000"], "almost O(n + ferries)", "O(n)")

E("garden-hoses", "Garden Hoses", "graphs", "union-find", "medium", "graph-valid-tree",
  "A garden has `n` taps, numbered from 0. Each entry `[a, b]` in `hoses` joins two different taps, and no pair appears twice. The plan is good if every tap is joined to every other one, directly or through others, and no hoses form a ring. Return True if the plan is good.",
  '''
def garden_hoses(n, hoses):
    # Joining n taps without a ring takes exactly n - 1 hoses.
    if len(hoses) != n - 1:
        return False
    leader = list(range(n))

    def find(tap):
        while leader[tap] != tap:
            leader[tap] = leader[leader[tap]]
            tap = leader[tap]
        return tap

    for a, b in hoses:
        first, second = find(a), find(b)
        if first == second:
            return False
        leader[first] = second
    return True''', '''
def garden_hoses(n, hoses):
    near = defaultdict(list)
    for a, b in hoses:
        near[a].append(b)
        near[b].append(a)
    before, todo = {0: None}, [0]
    while todo:
        tap = todo.pop()
        for other in near[tap]:
            if other == before[tap]:
                continue
            if other in before:
                return False
            before[other] = tap
            todo.append(other)
    return len(before) == n''',
  [('''
def garden_hoses(n, hoses):
    return len(hoses) == n - 1''', "misread"), (("    if len(hoses) != n - 1:\n        return False\n", ""), "misread")],
  ["How many hoses do you need for 5 taps, at least?", "With exactly n - 1 hoses, being connected and having no ring are the same thing.", "Check the number of hoses first. Then join groups one hose at a time. If both ends already belong to the same group, the hose closes a ring."],
  [[5, [[0, 2], [2, 1], [2, 4], [3, 4]]], [4, [[0, 1], [1, 2], [2, 0]]]], ["", "The hoses form a ring, and tap 3 is left out."],
  lambda: [[1, []], [2, []], [2, [[1, 0]]], [3, [[0, 1]]], [5, [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]]], [4, [[0, 1], [2, 3]]]] + [[n, [[r(0, i - 1), i] for i in range(1, n)]] for n in (4, 6, 12, 40)] + [[n, (lambda t: t[:-1] + [[0, 2]] if [0, 2] not in t else t[:-1])([[i - 1, i] for i in range(1, n)])] for n in (5, 9, 30)] + [[9000, [[i // 2, i] for i in range(1, 9000)]]],
  ["1 <= n <= 9000"], "almost O(n)", "O(n)")

E("robot-to-the-door", "Robot to the Door", "dynamic-programming", "grid-dp", "medium", "unique-paths",
  "A robot stands on the top left tile of a hall with `rows` rows and `columns` columns. The door is at the bottom right tile. The robot can only move one tile to the right or one tile down. Return the number of different ways to the door.",
  '''
def robot_to_the_door(rows, columns):
    ways = [1] * columns
    for _ in range(rows - 1):
        for col in range(1, columns):
            # From above, which is still stored here, plus from the left.
            ways[col] += ways[col - 1]
    return ways[-1]''', '''
def robot_to_the_door(rows, columns):
    top = bottom = 1
    for i in range(1, rows):
        top *= columns - 1 + i
        bottom *= i
    return top // bottom''',
  [(("range(rows - 1)", "range(rows)"), "off_by_one"), (("ways = [1] * columns", "ways = [0] * columns"), "wrong_start")],
  ["From which tiles can the robot step onto a given tile?", "The number of ways to a tile is the number for the tile above plus the number for the tile on the left.", "All tiles in the first row and first column have exactly one way. Fill the others row by row. One row is enough: before you change an entry, it still holds the value from above."],
  [[3, 7], [3, 2]], ["", "Right down down, down right down, down down right."], lambda: [[a, b] for a, b in ((1, 1), (1, 9), (9, 1), (2, 2), (3, 3), (7, 3), (10, 10), (23, 12), (51, 9), (100, 100))],
  ["1 <= rows, columns <= 100"], "O(rows · columns)", "O(columns)")

E("one-doctor", "One Doctor", "greedy", "sort-then-pick", "easy", "meeting-rooms",
  "`visits` lists the appointments of one doctor as `[start, end]`. Return True if the doctor can keep all of them, which means that no two overlap. A visit may start exactly when another one ends.",
  '''
def one_doctor(visits):
    visits = sorted(visits)
    # After sorting, only neighbours can be the first to overlap.
    for i in range(1, len(visits)):
        if visits[i][0] < visits[i - 1][1]:
            return False
    return True''', '''
def one_doctor(visits):
    return not any(a < d and c < b for i, (a, b) in enumerate(visits) for c, d in visits[i + 1:])''',
  [(("    visits = sorted(visits)\n", ""), "misread"), (("< visits[i - 1][1]", "<= visits[i - 1][1]"), "off_by_one")],
  ["Do you have to compare every visit with every other one?", "Put the visits in order of their start.", "Sort by start. Now each visit only needs to be compared with the one just before it. If it starts before that one ends, they overlap."],
  [[[[0, 30], [35, 40], [40, 50]]], [[[7, 10], [2, 8]]]], ["", "Between 7 and 8 there are two visits."],
  lambda: [[[]], [[[1, 2]]], [[[5, 8], [1, 5]]], [[[1, 9], [2, 3]]], [[[4, 6], [4, 6]]], [[[9, 10], [1, 2], [5, 7]]]] + [[(lambda m: random.sample([[m[2 * i], m[2 * i + 1]] for i in range(n)], n))(sorted(random.sample(range(9 * n), 2 * n)))] for n in (3, 6, 20, 90)] + [[[(lambda a: [a, a + r(1, 6)])(r(0, 9 * n)) for _ in range(n)]] for n in (3, 4, 9)] + [[[[i * 3, i * 3 + 3] for i in range(9000)]]],
  ["0 <= len(visits) <= 9000", "start < end"], "O(n log n)", "O(n)")

E("add-without-plus", "Add Without Plus", "others", "bit-tricks", "medium", "sum-of-two-integers",
  "The plus and minus keys of your keyboard are broken. Return the sum of `a` and `b` without using `+` or `-`. JOASE does not check which signs you use, so be honest. Both numbers and the sum lie between -2³¹ and 2³¹ - 1.",
  '''
def add_without_plus(a, b):
    mask = 0xFFFFFFFF
    while b & mask:
        # Xor adds without carrying. The shared ones are the carry.
        carry = (a & b) << 1
        a = a ^ b
        b = carry
    a &= mask
    # The highest of the 32 digits marks a negative number.
    return a if a <= mask >> 1 else ~(a ^ mask)''', '''
def add_without_plus(a, b):
    return sum([a, b])''',
  [(("return a if a <= mask >> 1 else ~(a ^ mask)", "return a"), "misread"), (("carry = (a & b) << 1", "carry = a & b"), "off_by_one")],
  ["What are 5 + 3 in binary, if you first ignore all carries?", "`a ^ b` is the sum without carries, and `(a & b) << 1` are the carries.", "Repeat: work out the sum without carries and the carries, then add these two the same way, until no carry is left. Python's numbers have no fixed length, so cut everything to 32 binary digits. If the highest digit is 1, the result is negative."],
  [[5, 3], [-2, 3]], ["", ""], lambda: [[a, b] for a, b in ((0, 0), (1, 1), (0, -7), (-1, 1), (-5, -9), (123456, 654321), (-2147483648, 0), (2147483647, -1), (1073741823, 1073741824), (-100, 37), (255, 1))],
  ["-2³¹ <= a, b, a + b < 2³¹"], "O(1)", "O(1)")

E("scattered-post-cards", "Scattered Postcards", "linked-list", "rewire-links", "medium", "copy-list-with-random-pointer",
  "A chain of postcards lies scattered on a table. Each entry of `cards` is `[id, text, next_id, friend_id]`: the card's id, its text, the id of the next card in the chain and the id of any card of the chain it mentions. The last two can be None. The chain starts at the card `first`. Copy the chain: return a list with one entry `[text, friend]` per card in chain order, where `friend` is the place of the mentioned card in the chain, counted from 0, or None. All cards belong to the chain. If `first` is None, return an empty list.",
  '''
def scattered_post_cards(cards, first):
    card_of = {card[0]: card for card in cards}
    # First walk: give every card its place in the copy.
    place = {}
    now = first
    while now is not None:
        place[now] = len(place)
        now = card_of[now][2]
    # Second walk: every mentioned card has a place by now.
    copy = []
    for card_id in place:
        _, text, _, friend = card_of[card_id]
        copy.append([text, None if friend is None else place[friend]])
    return copy''', '''
def scattered_post_cards(cards, first):
    order = []
    while first is not None:
        card = next(c for c in cards if c[0] == first)
        order.append(card)
        first = card[2]
    ids = [c[0] for c in order]
    return [[c[1], ids.index(c[3]) if c[3] is not None else None] for c in order]''',
  [(("None if friend is None else place[friend]", "place.get(friend, 0)"), "missed_empty"), (("place[friend]]", "friend]"), "misread")],
  ["A card mentions one that comes later in the chain. What do you not know yet when you copy it?", "Walk along the chain twice.", "In the first walk, note for each id its place in the copy. In the second walk, copy the text and look up the place of the mentioned card. A dictionary from old to new is the heart of every such copy."],
  [[[[7, "hi", 3, 3], [3, "yo", None, 7]], 7], [[], None]], ["The first card mentions the second one, and the other way round.", ""],
  lambda: [[[[1, "a", None, None]], 1], [[[1, "a", None, 1]], 1]] + [(lambda ids: [random.sample([[x, word(2), ids[i + 1] if i + 1 < n else None, random.choice(ids + [None])] for i, x in enumerate(ids)], n), ids[0]])(random.sample(range(9 * n), n)) for n in (2, 3, 4, 6, 10, 25, 60, 90, 6000)],
  ["0 <= len(cards) <= 6000", "All ids are different"], "O(n)", "O(n)")

E("top-score-board", "Top Score Board", "heap", "top-k", "easy", "kth-largest-element-in-a-stream",
  "A game keeps a board with the best `k` scores. It starts with the scores in `start`. Then the scores in `added` come in one by one. After each of them, note the k-th largest score so far. Equal scores count separately. Return these notes as a list. `start` holds at least k - 1 scores.",
  '''
def top_score_board(k, start, added):
    # The heap holds the k best scores, the lowest of them on top.
    board = list(start)
    heapify(board)
    notes = []
    for score in added:
        heappush(board, score)
        while len(board) > k:
            heappop(board)
        notes.append(board[0])
    return notes''', '''
def top_score_board(k, start, added):
    return [sorted(start + added[:i + 1])[-k] for i in range(len(added))]''',
  [(("while len(board) > k:", "if len(board) > k:"), "wrong_loop"), (("while len(board) > k:", "while len(board) >= k and len(board) > 1:"), "off_by_one")],
  ["Do you ever need a score that is not among the best k?", "Keep only the k best scores. The one you want is the smallest of them.", "Use a heap, which always shows its smallest value. Push each new score and remove the smallest while there are more than k. The top is then the k-th largest."],
  [[2, [6, 3], [7, 1, 9]], [1, [], [7, 2]]], ["After 7 the scores are 7 6 3, and the second is 6.", ""],
  lambda: [[2, [1], [1, 1]], [1, [9], [1, 10]], [4, [1, 2, 3], [0]]] + [[k, ints(k - 1 + r(0, n), -20, 60), ints(n, -20, 60)] for k, n in ((2, 4), (3, 6), (5, 9), (4, 20), (10, 50), (30, 80))] + [[500, ints(9000, 0, 10**6), ints(9000, 0, 10**6)]],
  ["1 <= k <= 500", "0 <= len(start), len(added) <= 9000"], "O((n + m) log n)", "O(n)")

E("village-notice-board", "Village Notice Board", "heap", "k-way-merge", "medium", "design-twitter",
  "In a village people pin up notes and follow each other. `steps` is a list of actions:\n\n- `[\"post\", person, note]`: the person pins up a note. All notes have different numbers.\n- `[\"follow\", a, b]`: from now on, a sees the notes of b.\n- `[\"unfollow\", a, b]`: a no longer sees them. If a did not follow b, nothing happens.\n- `[\"read\", person]`: the person sees the newest notes of everyone they follow and their own, at most 10, the newest first.\n\nReturn the lists of notes from all `read` steps in order.",
  '''
def village_notice_board(steps):
    notes = defaultdict(list)
    follows = defaultdict(set)
    seen = []
    for time, (action, person, *rest) in enumerate(steps):
        if action == "post":
            notes[person].append((time, rest[0]))
        elif action == "follow":
            follows[person].add(rest[0])
        elif action == "unfollow":
            follows[person].discard(rest[0])
        else:
            # Each person's notes are in order, so only the last one can be next.
            heap = []
            for other in follows[person] | {person}:
                if notes[other]:
                    last = len(notes[other]) - 1
                    when, note = notes[other][last]
                    heappush(heap, (-when, note, other, last))
            page = []
            while heap and len(page) < 10:
                _, note, other, i = heappop(heap)
                page.append(note)
                if i > 0:
                    when, earlier = notes[other][i - 1]
                    heappush(heap, (-when, earlier, other, i - 1))
            seen.append(page)
    return seen''', '''
def village_notice_board(steps):
    posts, follows, seen = [], set(), []
    for s in steps:
        if s[0] == "post":
            posts.append(s[1:])
        elif s[0] == "follow":
            follows.add((s[1], s[2]))
        elif s[0] == "unfollow":
            follows -= {(s[1], s[2])}
        else:
            seen.append([n for p, n in reversed(posts) if p == s[1] or (s[1], p) in follows][:10])
    return seen''',
  [(("follows[person] | {person}", "follows[person]"), "misread"), (("len(page) < 10", "len(page) <= 10"), "off_by_one")],
  ["Do you need all notes of everyone to find the newest 10?", "Each person's notes are already in order. Merge the ends of these lists.", "Store the notes per person with the time. To read, put the newest note of each followed person in a heap. Take out the newest one, and put in the note before it from the same person. Stop after 10."],
  [[[['post', 3, 11], ['follow', 4, 3], ['read', 4], ['post', 4, 12], ['post', 3, 13], ['read', 4], ['unfollow', 4, 3], ['read', 4]]], [[["read", 5]]]], ["Person 4 sees the notes of person 3 only while following them.", ""],
  lambda: [[[["unfollow", 1, 2], ["read", 1]]], [[["follow", 1, 1], ["post", 1, 5], ["read", 1]]], [[["post", 1, i] for i in range(12)] + [["read", 1]]]] + [[[random.choice([["post", r(1, 4), i], ["post", r(1, 4), i], ["read", r(1, 4)], ["follow", r(1, 4), r(1, 4)], ["follow", r(1, 4), r(1, 4)], ["unfollow", r(1, 4), r(1, 4)]]) for i in range(n)]] for n in (10, 20, 40, 60, 90, 200)] + [[[["follow", 0, p] for p in range(1, 60)] + [["post", r(0, 59), i] if i % 3 else ["read", 0] for i in range(7000)]]],
  ["1 <= len(steps) <= 8000"], "O(followed people) per read", "O(notes)")

E("way-to-the-exit", "Way to the Exit", "graphs", "breadth-first-search", "medium", "walls-and-gates",
  "A floor plan `plan` marks walls with -1, exits with 0 and rooms with 1. From a field you can step up, down, left or right, but not into a wall. Return a new plan of the same size: walls stay -1, and every other field holds the number of steps to its nearest exit. A room from which no exit can be reached holds -2.",
  '''
def way_to_the_exit(plan):
    height, width = len(plan), len(plan[0])
    steps = [[-1 if field == -1 else 0 if field == 0 else -2 for field in row] for row in plan]
    # Start from all exits at once, so every room is reached from its nearest one.
    queue = deque((y, x) for y in range(height) for x in range(width) if plan[y][x] == 0)
    while queue:
        y, x = queue.popleft()
        for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= a < height and 0 <= b < width and steps[a][b] == -2:
                steps[a][b] = steps[y][x] + 1
                queue.append((a, b))
    return steps''', '''
def way_to_the_exit(plan):
    h, w = len(plan), len(plan[0])
    far = [[0 if f == 0 else inf for f in row] for row in plan]
    changed = True
    while changed:
        changed = False
        for y in range(h):
            for x in range(w):
                if plan[y][x] != -1:
                    for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                        if 0 <= a < h and 0 <= b < w and plan[a][b] != -1 and far[a][b] + 1 < far[y][x]:
                            far[y][x], changed = far[a][b] + 1, True
    return [[-1 if plan[y][x] == -1 else -2 if far[y][x] == inf else far[y][x] for x in range(w)] for y in range(h)]''',
  [(("queue.popleft()", "queue.pop()"), "wrong_structure"), (("steps[a][b] == -2", "steps[a][b] < 0"), "misread")],
  ["What is slow about starting a search from every room?", "Turn it round: start at the exits.", "Put all exits in one queue. The wave reaches every room first from its nearest exit, so the first number written is the right one. Rooms the wave never reaches keep the mark."],
  [[[[0, 1, 1], [-1, -1, 1], [1, 1, 1]]], [[[1, -1, 0]]]], ["", "The wall blocks the only way."],
  lambda: [[[[0]]], [[[1]]], [[[-1]]], [[[0, 1, 1, 1, 0]]]] + [[[[random.choice([-1, 1, 1, 1, 1, 0] if r(0, 2) == 0 else [-1, 1, 1, 1]) for _ in range(w)] for _ in range(h)]] for h, w in ((2, 3), (3, 3), (4, 5), (6, 6), (9, 12), (20, 20))] + [[[[0 if y == x == 0 else 1 for x in range(130)] for y in range(130)]]],
  ["1 <= rows, columns <= 130"], "O(rows · columns)", "O(rows · columns)")

E("shortest-tour", "Shortest Fitting Tour", "heap", "event-sweep", "hard", "minimum-interval-to-include-each-query",
  "`tours` lists guided tours as `[first_day, last_day]`, both included. The length of a tour is its number of days. For each day in `days`, find the shortest tour that is running on that day. Return its length, or -1 if there is no tour. Give the answers in the order of `days`.",
  '''
def shortest_tour(tours, days):
    tours = sorted(tours)
    running = []
    answers = {}
    i = 0
    for day in sorted(set(days)):
        while i < len(tours) and tours[i][0] <= day:
            first, last = tours[i]
            heappush(running, (last - first + 1, last))
            i += 1
        # A tour that is over can go once it is on top. Below, it does no harm.
        while running and running[0][1] < day:
            heappop(running)
        answers[day] = running[0][0] if running else -1
    return [answers[day] for day in days]''', '''
def shortest_tour(tours, days):
    return [min((b - a + 1 for a, b in tours if a <= d <= b), default=-1) for d in days]''',
  [(("last - first + 1", "last - first"), "off_by_one"), (("while running and running[0][1] < day:", "if running and running[0][1] < day:"), "wrong_loop")],
  ["If you go through the days in order, which tours do you have to add, and which can you forget?", "Sort tours and days. Keep the running tours in a heap, the shortest on top.", "For each day push all tours that have begun, with their length and last day. Then remove tours from the top while they are over. The top is the shortest one still running. Store the answer per day, because the days were not in order."],
  [[[[2, 3], [1, 6], [5, 5], [5, 8]], [2, 5, 7, 9]], [[[5, 6]], [1]]], ["On day 5 the tour of a single day fits.", ""],
  lambda: [[[], [3]], [[[1, 1]], [1, 1, 2]], [[[1, 9], [2, 3], [4, 5]], [6, 3, 5]]] + [[[(lambda a: [a, a + r(0, 8)])(r(0, 4 * n)) for _ in range(n)], ints(m, 0, 4 * n + 8)] for n, m in ((3, 5), (5, 8), (9, 12), (20, 30), (60, 80), (90, 90))] + [[[(lambda a: [a, a + r(0, 900)])(r(0, 10**6)) for _ in range(6000)], ints(6000, 0, 10**6)]],
  ["0 <= len(tours) <= 6000", "1 <= len(days) <= 6000"], "O((n + m) log n)", "O(n)")

E("four-lamp-posts", "Four Lamp Posts", "hashing", "counting", "medium", "detect-squares",
  "Workers put up lamp posts on a map. `steps` is a list of actions:\n\n- `[\"add\", x, y]` puts a post at the point (x, y). There can be several posts at the same point.\n- `[\"count\", x, y]` asks: in how many ways can you choose three posts that form a square together with the point (x, y)? The sides of the square must run along the axes, and it must not have size 0. Posts at the same point count as different posts.\n\nReturn the answers of all `count` steps in order.",
  '''
def four_lamp_posts(steps):
    posts = Counter()
    answers = []
    for action, x, y in steps:
        if action == "add":
            posts[x, y] += 1
            continue
        total = 0
        # The opposite corner fixes the whole square.
        for (a, b), copies in list(posts.items()):
            if a != x and abs(a - x) == abs(b - y):
                total += copies * posts[a, y] * posts[x, b]
        answers.append(total)
    return answers''', '''
def four_lamp_posts(steps):
    posts, answers = [], []
    for action, x, y in steps:
        if action == "add":
            posts.append((x, y))
        else:
            total = 0
            for a, b in posts:
                if b == y and a != x:
                    for s in (a - x, x - a):
                        total += posts.count((x, y + s)) * posts.count((a, y + s))
            answers.append(total)
    return answers''',
  [(("if a != x and abs", "if abs"), "missed_empty"), (("total += copies * posts[a, y] * posts[x, b]", "total += posts[a, y] * posts[x, b] > 0"), "wrong_duplicates")],
  ["You know one corner and guess the opposite one. Where are the other two?", "Count the posts at each point, and go through all possible opposite corners.", "A post is an opposite corner if it is equally far away in x and in y, and not at distance 0. The other two corners are then fixed. Multiply the numbers of posts at all three points."],
  [[[['add', 1, 1], ['add', 1, 4], ['add', 4, 1], ['count', 4, 4], ['count', 2, 3], ['add', 4, 1], ['count', 4, 4]]], [[["count", 0, 0]]]], ["With a second post at (4, 1) there are two ways.", ""],
  lambda: [[[["add", 1, 1], ["add", 1, 1], ["add", 1, 1], ["count", 1, 1]]], [[["add", 0, 1], ["add", 1, 0], ["add", 1, 1], ["count", 0, 0], ["count", 1, 1]]]] + [[[["add", r(0, m), r(0, m)] if random.random() < .7 else ["count", r(0, m), r(0, m)] for _ in range(n)]] for n, m in ((10, 2), (20, 2), (30, 3), (60, 4), (90, 5), (150, 6))] + [[[["add", r(0, 40), r(0, 40)] if i % 2 else ["count", r(0, 40), r(0, 40)] for i in range(3000)]]] + [[[["add", 2, 2], ["add", 0, 2], ["add", 2, 0], ["add", 4, 2], ["add", 4, 0], ["count", 0, 0], ["count", 2, 0]]]],
  ["1 <= len(steps) <= 3000"], "O(different points) per count", "O(different points)")
