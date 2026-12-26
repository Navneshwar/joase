import random
r = random.randint
P = []
def E(**k): P.append(k)


from textwrap import indent


def problem(id, slug, method, level, args, statement, shown, why, more, limits,
            time, space, hints, solution, second, mistake, **options):
    name = id.replace("-", "_")
    def function(body):
        return f"def {name}({args}):\n" + indent(body.strip("\n"), "    ")
    old, new, label = mistake
    E(id=id, title=id.replace("-", " ").title(), leetcode=slug, topic=topic,
      method=method, level=level, statement=statement, shown=shown, whys=why,
      more=more, limits=limits, time=time, space=space, hints=hints.split("|"),
      solution=function(solution), second=function(second),
      wrong=[((old, new), label)], **options)


topic = "trees"
depth = "tree-depth-first"
levels = "tree-level-order"
bst = "search-tree-order"
tdp = "tree-dp"
tree_limits = ["At most 8191 nodes and 120 levels per tree.", "Node values are integers from -10000 to 10000."]
one = dict(kinds=["tree"])
node = dict(kinds=["tree"], nodes_out=True)


def shapes():
    return [[], [0], [-4], [4, None, 2], [5, -3, None, 8], [2, 2, 2, 2],
            [9, 3, 1, None, 4, 8], [0, -1, 1, -2, None, None, 2],
            [r(-15, 15) for _ in range(31)], [r(-100, 100) for _ in range(8191)]]


def trees():
    return [[s] for s in shapes()]


def search_trees():
    def ordered(values):
        if not values:
            return []
        pending = [values]
        flat = []
        while pending:
            children = []
            for group in pending:
                if group:
                    mid = len(group) // 2
                    flat.append(group[mid])
                    children.extend([group[:mid], group[mid + 1:]])
                else:
                    flat.append(None)
            pending = children
        while flat and flat[-1] is None:
            flat.pop()
        return flat
    return [[], [0], [-5], [6, None, 8], [8, 6, None, 4], [5, 2, 9, 1, 4, 7, 10],
            [4, -2, 8, None, 3, 5, 11, 0], ordered(list(range(-7, 9))),
            ordered(list(range(-51, 52))), ordered(list(range(-4095, 4096)))]


problem("switchback-labels", "binary-tree-zigzag-level-order-traversal", levels, "medium", "root",
"A gardener labels each fork of a binary tree. Return one list of labels per level, starting at the root. Read the root level left to right, the next right to left, and keep alternating. Skip missing nodes. An empty tree gives an empty list.",
[[[8, 3, 6, None, 5, 4]], [[]]], ["Read 6 before 3, then 5 before 4.", "There are no levels."], trees, tree_limits,
"O(n)", "O(n)", "Which nodes share a level?|Use a breadth-first traversal.|Collect one row before visiting its children. Reverse every other completed row.", """
rows = []
line = [root] if root else []
while line:
    labels = [node.val for node in line]
    rows.append(labels[::-1] if len(rows) % 2 else labels)
    line = [child for node in line for child in (node.left, node.right) if child]
return rows""", """
rows = []
def walk(node, depth):
    if node:
        if depth == len(rows):
            rows.append([])
        rows[depth].append(node.val)
        walk(node.left, depth + 1)
        walk(node.right, depth + 1)
walk(root, 0)
for i in range(1, len(rows), 2):
    rows[i].reverse()
return rows""", ("len(rows) % 2", "len(rows) % 2 == 0", "wrong_order"), **one)

problem("longest-pipe-run", "diameter-of-binary-tree", tdp, "easy", "root",
"A pipe joins each fork in a binary tree to each of its children. Return the largest number of pipes on a route between any two forks. A route can go up and down but cannot visit a fork twice. Return 0 for at most one fork.",
[[[9, 4, None, 7, 5, 2, None, None, 1]], [[3]]], ["The route from 2 to 1 uses four pipes.", ""], trees, tree_limits,
"O(n)", "O(h) for height h", "Where does a route turn downward?|Measure subtree heights from the leaves up.|At each fork, join its two deepest arms for a candidate route. Return only the longer arm to its parent.", """
longest = 0
def height(node):
    nonlocal longest
    if not node:
        return 0
    left, right = height(node.left), height(node.right)
    longest = max(longest, left + right)
    return 1 + max(left, right)
height(root)
return longest""", """
if not root:
    return 0
def farthest(start, edges):
    queue = [(start, None, 0)]
    for node, parent, distance in queue:
        for other in edges[node]:
            if other != parent:
                queue.append((other, node, distance + 1))
    return queue[-1]
edges = defaultdict(list)
stack = [root]
while stack:
    node = stack.pop()
    for child in (node.left, node.right):
        if child:
            edges[node].append(child)
            edges[child].append(node)
            stack.append(child)
end = farthest(root, edges)[0]
return farthest(end, edges)[2]""", ("left + right)", "left + right + 1)", "off_by_one"), **one)


def traversal_cases():
    cases = []
    for size in [0, 1, 2, 4, 5, 8, 13, 21, 55, 4095]:
        visits = []
        def post(lo, hi):
            if lo < hi:
                mid = (lo + hi) // 2 if size > 55 else r(lo, hi - 1)
                post(lo, mid)
                post(mid + 1, hi)
                visits.append(mid - size // 2)
        post(0, size)
        cases.append([list(range(- (size // 2), size - size // 2)), visits])
    return cases


problem("restore-the-forks", "construct-binary-tree-from-inorder-and-postorder-traversal", depth, "medium", "across, closing",
"Two logs describe the same binary tree of distinct fork labels. At each fork, `across` records the left subtree, the fork, then the right subtree. The `closing` log records left subtree, right subtree, then fork. Return the reconstructed root, or None for empty logs. Examples display the tree level by level.",
[[[7, 2, 8, 1], [7, 8, 1, 2]], [[], []]], ["2 closes last. Its right child is 1, which has left child 8.", ""], traversal_cases, tree_limits,
"O(n)", "O(n)", "Which log reveals the root immediately?|Index the inorder log by label.|Read the closing log backwards. Build the right subtree first because its last entry is next.", """
position = {value: i for i, value in enumerate(across)}
end = len(closing)
def build(lo, hi):
    nonlocal end
    if lo >= hi:
        return None
    end -= 1
    root = TreeNode(closing[end])
    mid = position[root.val]
    root.right = build(mid + 1, hi)
    root.left = build(lo, mid)
    return root
return build(0, len(across))""", """
if not across:
    return None
# The last closing time in each inorder interval identifies its root.
rank = {v: i for i, v in enumerate(closing)}
def choose(values):
    if values:
        value = max(values, key=rank.get)
        i = values.index(value)
        node = TreeNode(value)
        node.left = choose(values[:i])
        node.right = choose(values[i+1:])
        return node
return choose(across)""", ("root.right = build(mid + 1, hi)\n        root.left = build(lo, mid)", "root.left = build(lo, mid)\n        root.right = build(mid + 1, hi)", "wrong_order"), nodes_out=True)

problem("signed-trail-slips", "path-sum-ii", depth, "medium", "root, target",
"Each stop in a binary trail tree has a signed adjustment. Return the lists of adjustments along all root-to-leaf trails whose total equals `target`. A leaf has no children. List trails left to right and keep a separate entry for each matching leaf, even if two trails read the same. Return [] if none match.",
[[[3, 2, 2, -1, None, None, -1], 4], [[3, 2], 3]], ["Both leaves give the same sequence.", "The root is not a leaf."],
lambda: [[s, 0 if not s else sum(s[:1])] for s in shapes()] + [[[2, 3, -1, 4], 9]], tree_limits + ["-1200000 <= target <= 1200000"],
"O(n + output size)", "O(h) plus output", "When is a trail complete?|Backtrack with one current trail.|Subtract the current value from the amount still needed. Copy a matching trail before undoing the last step.", """
found = []
trail = []
def visit(node, remaining):
    if not node:
        return
    trail.append(node.val)
    remaining -= node.val
    if not node.left and not node.right and remaining == 0:
        found.append(trail.copy())
    visit(node.left, remaining)
    visit(node.right, remaining)
    trail.pop()
visit(root, target)
return found""", """
queue = [(root, [])] if root else []
matches = []
for node, prefix in queue:
    path = prefix + [node.val]
    if not node.left and not node.right and sum(path) == target:
        matches.append(path)
    for child in (node.left, node.right):
        if child:
            queue.append((child, path))
# Traverse in leaf order using an explicit stack instead of sorting by values.
return collect if False else matches""".replace("queue = [(root, [])] if root else []", "stack = [(root, [])] if root else []").replace("for node, prefix in queue:", "while stack:\n    node, prefix = stack.pop()").replace("(node.left, node.right)", "(node.right, node.left)").replace("queue.append", "stack.append").split("# Traverse")[0] + "return matches", ("not node.left and not node.right and remaining", "remaining", "misread"), kinds=["tree", None])

def distinct_cases():
    for s in shapes()[1:]:
        values = random.sample(range(-10000, 10001), sum(x is not None for x in s))
        it = iter(values)
        yield [next(it) if x is not None else None for x in s], values


problem("shared-junction", "lowest-common-ancestor-of-a-binary-tree", depth, "medium", "root, first, second",
"Two stations in a rooted binary tree have labels `first` and `second`. Labels are unique and both stations exist. Return the label of the deepest junction on both root-to-station routes. A station lies on its own route, and the two requested labels may be equal.",
[[[6, 8, 1, None, 9], 8, 9], [[6, 8, 1], 8, 1]], ["The route to 9 already passes through 8.", ""],
lambda: [[s, v[-1], v[len(v)//2]] for s, v in distinct_cases()], tree_limits,
"O(n)", "O(h)", "What if the labels lie in different child subtrees?|Search both branches recursively.|Return a requested station as soon as you reach it. If both branches report a station, their parent joins the routes.", """
def locate(node):
    if not node or node.val in (first, second):
        return node
    left, right = locate(node.left), locate(node.right)
    if left and right:
        return node
    return left or right
return locate(root).val""", """
parents = {root.val: None}
queue = [root]
for node in queue:
    for child in (node.left, node.right):
        if child:
            parents[child.val] = node.val
            queue.append(child)
ancestors = set()
while first is not None:
    ancestors.add(first)
    first = parents[first]
while second not in ancestors:
    second = parents[second]
return second""", ("if left and right:\n            return node", "if left and right:\n            return left", "wrong_return"), kinds=["tree", None, None])

problem("left-pan-weights", "sum-of-left-leaves", depth, "easy", "root",
"A hanging mobile is a binary tree. Add the values of leaves that hang directly from their parent's left hook. A leaf has no children. The root hangs from neither hook. Return the sum, or 0 if no leaf qualifies.",
[[[8, -3, 2, None, None, 6, 9]], [[7]]], ["The left-hook leaves weigh -3 and 6.", ""], trees, tree_limits,
"O(n)", "O(h)", "Does every left child qualify?|Carry the incoming side during a depth-first walk.|At a leaf, count its value only after a left step. Add the contributions of both branches.", """
def weigh(node, on_left):
    if not node:
        return 0
    if not node.left and not node.right:
        return node.val if on_left else 0
    return weigh(node.left, True) + weigh(node.right, False)
return weigh(root, False)""", """
queue = [root] if root else []
total = 0
for parent in queue:
    leaf = parent.left
    if leaf and not (leaf.left or leaf.right):
        total += leaf.val
    queue.extend(child for child in (parent.left, parent.right) if child)
return total""", ("weigh(root, False)", "weigh(root, True)", "wrong_start"), **one)

problem("nearest-trail-end", "minimum-depth-of-binary-tree", levels, "easy", "root",
"A walker starts at the root of a binary trail map and walks down to a leaf, a stop with no children. Return the fewest stops on such a route, counting both ends. An empty map has 0 stops.",
[[[8, None, 3, 4]], [[9, 2, 4, None, 3]]], ["The only route visits 8, 3 and 4.", "The right child ends the shorter route."], trees, tree_limits,
"O(n)", "O(w) for maximum level size w", "Which end will you reach first if you explore by level?|Use a breadth-first search.|Start the root at depth one. Stop as soon as a node has no children.", """
if not root:
    return 0
queue = deque([(root, 1)])
while queue:
    node, stops = queue.popleft()
    if not node.left and not node.right:
        return stops
    for child in (node.left, node.right):
        if child:
            queue.append((child, stops + 1))""", """
def shortest(node):
    if not node:
        return inf
    if not (node.left or node.right):
        return 1
    return 1 + min(shortest(node.left), shortest(node.right))
return shortest(root) if root else 0""", ("not node.left and not node.right", "not node.left or not node.right", "misread"), **one)

problem("balcony-readings", "average-of-levels-in-binary-tree", levels, "easy", "root",
"Each lamp in a binary display carries an integer reading. Return the arithmetic mean of the readings at each depth, from the root down. Count only lamps that exist. Round each mean to two decimal places using Python's `round(mean, 2)`. An empty display gives [].",
[[[4, 7, -2, 3, 4, None, 4]], [[]]], ["The bottom lamps have mean 11/3, which rounds to 3.67.", ""], trees, tree_limits,
"O(n)", "O(w) plus output", "Which readings belong in the same average?|Process one level at a time.|Divide the level total by its lamp count. Collect the children for the next level.", """
row = [root] if root else []
means = []
while row:
    means.append(round(sum(n.val for n in row) / len(row), 2))
    row = [c for n in row for c in (n.left, n.right) if c]
return means""", """
totals, counts = [], []
def visit(node, d):
    if node:
        if d == len(totals):
            totals.append(0)
            counts.append(0)
        totals[d] += node.val
        counts[d] += 1
        visit(node.left, d+1)
        visit(node.right, d+1)
visit(root, 0)
return [round(a/b, 2) for a,b in zip(totals, counts)]""", ("/ len(row), 2", "/ len(row), 1", "misread"), **one)

problem("rack-span", "maximum-width-of-binary-tree", levels, "medium", "root",
"A rack has a slot for every position in a full binary tree. On each level, number the slots from the left starting at 0. The children of slot i occupy slots 2i and 2i+1 on the next level. The span runs from the first occupied slot through the last, counting both slots and all gaps between. Return the largest level span, or 0 for an empty rack.",
[[[4, 8, 3, 9, None, None, 1]], [[]]], ["The bottom row occupies slots 0 and 3, so its span is 4.", ""], trees, tree_limits,
"O(n)", "O(w)", "Must you store the empty slots?|Track slot numbers during level-order traversal.|Keep each node alongside its slot. The two end slots give the width without filling the gaps.", """
row = [(root, 0)] if root else []
widest = 0
while row:
    widest = max(widest, row[-1][1] - row[0][1] + 1)
    row = [(child, 2 * slot + side) for node, slot in row
           for side, child in enumerate((node.left, node.right)) if child]
return widest""", """
first = {}
def span(node, d, slot):
    if not node:
        return 0
    first.setdefault(d, slot)
    return max(slot-first[d]+1, span(node.left, d+1, 2*slot),
               span(node.right, d+1, 2*slot+1))
return span(root, 0, 0)""", ("row[-1][1] - row[0][1] + 1", "len(row)", "misread"), **one)

problem("overlay-the-lamps", "merge-two-binary-trees", depth, "easy", "first, second",
"Lay two binary lamp displays over each other, aligning their roots and matching left and right slots. Return the root of a display with a lamp wherever either input has one. At each occupied slot add the values present there. A total of zero still makes a lamp. Two empty displays give an empty tree.",
[[[4, -3, None], [-4, None, 8]], [[], [5]]], ["The aligned roots make a zero lamp. Their children occupy different slots.", ""],
lambda: [[a, b] for a, b in zip(shapes(), reversed(shapes()))], tree_limits,
"O(n + m)", "O(h) plus output", "What happens when just one side has a lamp?|Recurse on aligned pairs of slots.|Keep a lone subtree as it is. Where both roots exist, add their values and merge matching children.", """
if not first or not second:
    return first or second
merged = TreeNode(first.val + second.val)
merged.left = overlay_the_lamps(first.left, second.left)
merged.right = overlay_the_lamps(first.right, second.right)
return merged""", """
slots = {}
for start in (first, second):
    queue = [(start, 1)] if start else []
    for node, i in queue:
        slots[i] = slots.get(i, 0) + node.val
        for j, child in enumerate((node.left, node.right)):
            if child:
                queue.append((child, 2*i+j))
nodes = {i: TreeNode(v) for i,v in slots.items()}
for i, node in nodes.items():
    node.left = nodes.get(2*i)
    node.right = nodes.get(2*i+1)
return nodes.get(1)""", ("return first or second", "return None", "wrong_return"), kinds=["tree", "tree"], nodes_out=True)


search_limits = tree_limits + ["The input is a binary search tree with distinct values."]


problem("retire-a-bin", "delete-node-in-a-bst", bst, "medium", "root, key",
"A store keeps distinct bin numbers in a binary search tree. Remove the bin numbered `key` if present and return the resulting root. Leave other links alone except as follows. Replace a deleted bin with its only child, or with an empty link if it has no children. If it has two children, copy the smallest number in its right subtree into the bin, then remove that number from the right subtree by the same rules.",
[[[6, 2, 9, None, None, 7, 11, None, 8], 6], [[4], 7]], ["7 replaces 6. The old 7 has one child, so 8 takes its place.", ""],
lambda: [[s, (s[0] if s else 3)] for s in search_trees()] + [[[6, 3, 9, 2, 4], 3]], search_limits,
"O(h)", "O(h)", "Which branch can contain the requested number?|Follow search-tree order.|Splice out a bin immediately when it has at most one child. For two children, find the successor and delete its original occurrence.", """
if not root:
    return None
if key < root.val:
    root.left = retire_a_bin(root.left, key)
elif key > root.val:
    root.right = retire_a_bin(root.right, key)
else:
    if not root.left or not root.right:
        return root.left or root.right
    successor = root.right
    while successor.left:
        successor = successor.left
    root.val = successor.val
    root.right = retire_a_bin(root.right, successor.val)
return root""", """
# Preorder insertion recreates a BST. Substitute the successor in that order.
order = []
removed = None
stack = [root] if root else []
while stack:
    current = stack.pop()
    if current is not removed:
        if current.val != key:
            order.append(current.val)
        elif current.left and current.right:
            removed = current.right
            while removed.left:
                removed = removed.left
            order.append(removed.val)
    stack.extend(c for c in (current.right, current.left) if c)
result = None
for v in order:
    if result is None:
        result = TreeNode(v)
        continue
    p = result
    while True:
        side = 'left' if v < p.val else 'right'
        if getattr(p, side) is None:
            setattr(p, side, TreeNode(v))
            break
        p = getattr(p, side)
return result""", ("return root.left or root.right", "return root.left", "wrong_return"), kinds=["tree", None], nodes_out=True)


def bands():
    for i, s in enumerate(search_trees()):
        low, high = [(-5, 5), (0, 0), (1, 3), (8, 8), (-8, -3)][i % 5]
        yield [s, low, high]


problem("keep-a-bin-band", "trim-a-binary-search-tree", bst, "medium", "root, low, high",
"A stockroom keeps distinct bin numbers in a binary search tree. Keep just the bins from `low` through `high`, inclusive. Return the new root. Preserve the original left and right branches among survivors. When a bin is too small, replace it with its trimmed right branch. When it is too large, replace it with its trimmed left branch. If nothing survives, return an empty tree.",
[[[6, 2, 9, 1, 4, 8, 12], 4, 9], [[4], 6, 8]], ["4 takes the place of 2, and 12 falls outside the band.", ""], bands, search_limits + ["low <= high"],
"O(n)", "O(h)", "Can both branches of a rejected bin contain survivors?|Prune using search-tree order.|Follow only the possible branch for an out-of-band root. Trim both children of an accepted root.", """
if not root:
    return None
if root.val < low:
    return keep_a_bin_band(root.right, low, high)
if root.val > high:
    return keep_a_bin_band(root.left, low, high)
root.left = keep_a_bin_band(root.left, low, high)
root.right = keep_a_bin_band(root.right, low, high)
return root""", """
result = None
stack = [root] if root else []
while stack:
    n = stack.pop()
    stack.extend(c for c in (n.right,n.left) if c)
    if low <= n.val <= high:
        fresh = TreeNode(n.val)
        if not result:
            result = fresh
            continue
        p = result
        side = 'left' if n.val < p.val else 'right'
        while getattr(p, side):
            p = getattr(p, side)
            side = 'left' if n.val < p.val else 'right'
        setattr(p, side, fresh)
return result""", ("root.val < low", "root.val <= low", "off_by_one"), kinds=["tree", None, None], nodes_out=True)

problem("band-inventory", "range-sum-of-bst", bst, "easy", "root, low, high",
"Each bin in a binary search tree carries a distinct signed number. Return the sum of the bin numbers from `low` through `high`, counting both boundaries. An empty selection has sum 0.",
[[[6, 2, 9, -1, 4, 8], 4, 8], [[3], 4, 5]], ["4, 6 and 8 add to 18.", ""], bands, search_limits + ["low <= high"],
"O(n) worst case", "O(h)", "When can you skip a whole branch?|Use the ordering of a search tree.|Go right past a number below the band and left past one above it. Otherwise add the number and inspect both branches.", """
if not root:
    return 0
if root.val < low:
    return band_inventory(root.right, low, high)
if root.val > high:
    return band_inventory(root.left, low, high)
return root.val + band_inventory(root.left, low, high) + band_inventory(root.right, low, high)""", """
queue = [root] if root else []
total = 0
for bin in queue:
    if low <= bin.val <= high:
        total += bin.val
    queue.extend(c for c in (bin.left,bin.right) if c)
return total""", ("root.val > high", "root.val >= high", "off_by_one"), kinds=["tree", None, None])

problem("harvest-rest", "house-robber-iii", tdp, "medium", "root",
"A grower may harvest any set of plots in a binary tree except a plot and its direct child together. Each value is the net gain for harvesting that plot. Return the greatest total gain. Picking nothing earns 0, even in an empty orchard.",
[[[6, 4, 5, 3, None, -2, 4]], [[-3]]], ["Pick the root and the two profitable grandchildren for 13.", ""], trees, tree_limits,
"O(n)", "O(h)", "What choice does picking a parent rule out?|Keep two totals per subtree.|Picking the root forces both children to rest. Resting the root leaves each child free to take its better option.", """
def gains(node):
    if not node:
        return 0, 0
    left_pick, left_rest = gains(node.left)
    right_pick, right_rest = gains(node.right)
    return (node.val + left_rest + right_rest,
            max(left_pick, left_rest) + max(right_pick, right_rest))
return max(gains(root))""", """
@cache
def best(n):
    if not n:
        return 0
    children = [c for c in (n.left,n.right) if c]
    take = n.val + sum(best(g) for c in children for g in (c.left,c.right))
    return max(take, sum(best(c) for c in children))
return best(root)""", ("left_rest + right_rest", "left_pick + right_pick", "misread"), **one)

problem("orchard-beacons", "binary-tree-cameras", tdp, "hard", "root",
"Install beacons at forks in a binary orchard. One beacon lights its own fork, its parent if present, and each direct child. Return the fewest beacons that light every fork. Fork values are labels and do not affect coverage. An empty orchard needs 0.",
[[[4, 1, None, 7, 8]], [[3, 2, 1, 4, 5, 6, 7]]], ["One beacon at 1 lights all four forks.", "The two children of the root can light the entire tree."], trees, tree_limits,
"O(n)", "O(h)", "Where can a beacon cover an unlit leaf and also reach upward?|Make coverage decisions from the bottom up.|Install a beacon if a child still needs light. After the walk, check whether the root needs its own beacon.", """
count = 0
def state(node):
    nonlocal count
    if not node:
        return 'lit'
    children = (state(node.left), state(node.right))
    if 'dark' in children:
        count += 1
        return 'beacon'
    return 'lit' if 'beacon' in children else 'dark'
root_state = state(root)
return count + (root_state == 'dark')""", """
@cache
def cost(n, has, parent_has):
    if not n:
        return inf if has else 0
    options = []
    for left in (False, True):
        for right in (False, True):
            if has or parent_has or left or right:
                options.append(int(has) + cost(n.left,left,has) + cost(n.right,right,has))
    return min(options)
return min(cost(root,False,False), cost(root,True,False))""", ("count + (root_state == 'dark')", "count", "missed_empty"), **one)

problem("fork-itineraries", "binary-tree-paths", depth, "easy", "root",
"A trail register needs one itinerary for every leaf in a binary tree. Return a list of lists. Each inner list gives the integer labels from the root down through that leaf. Visit left branches before right branches. Keep repeated itineraries, one per leaf. An empty tree gives [].",
[[[5, 8, 1, None, -2]], [[4]]], ["The left itinerary ends at -2. The right itinerary ends at 1.", ""], trees, tree_limits,
"O(n + output size)", "O(h) plus output", "When should an itinerary be copied?|Backtrack along a root-to-leaf trail.|Append the current label before visiting children. Save a copy at each leaf, then remove the label on the way back.", """
result, path = [], []
def walk(node):
    if node:
        path.append(node.val)
        if not node.left and not node.right:
            result.append(path.copy())
        walk(node.left)
        walk(node.right)
        path.pop()
walk(root)
return result""", """
if not root:
    return []
if not (root.left or root.right):
    return [[root.val]]
suffixes = fork_itineraries(root.left) + fork_itineraries(root.right)
return [[root.val] + tail for tail in suffixes]""", ("result.append(path.copy())", "result.append(path)", "changed_while_looping"), **one)

problem("matching-fringe", "leaf-similar-trees", depth, "easy", "first, second",
"Two mobiles may have different shapes. For each one, read the values of its leaves from left to right, keeping repeats. A leaf has no children. Return True if the two sequences match exactly, otherwise False. An empty mobile has an empty sequence.",
[[[7, 2, 5], [1, 2, 9, None, None, 5]], [[7, 2, 5], [1, 5, 2]]], ["Both fringes read 2, 5.", "The same two values appear in opposite orders."],
lambda: [[s,s] for s in shapes()] + [[[],[0]], [[2,2,2],[2]]], tree_limits,
"O(n + m)", "O(h1 + h2)", "Which parts of the mobiles affect the reading?|Stream leaves with a depth-first traversal.|Yield only leaves, visiting left before right. Compare the streams until a mismatch or their ends.", """
def leaves(root):
    stack = [root] if root else []
    while stack:
        node = stack.pop()
        if not node.left and not node.right:
            yield node.val
        stack.extend(c for c in (node.right, node.left) if c)
return all(a == b for a, b in zip_longest(leaves(first), leaves(second)))""", """
def fringe(n):
    if not n:
        return []
    if not (n.left or n.right):
        return [n.val]
    return fringe(n.left) + fringe(n.right)
return fringe(first) == fringe(second)""", ("zip_longest(", "zip(", "wrong_loop"), kinds=["tree","tree"])

problem("heavier-bin-totals", "convert-bst-to-greater-tree", bst, "medium", "root",
"Each bin in a binary search tree has a distinct signed number. Replace each number v with the sum of all original bin numbers greater than or equal to v. Return the root with exactly the original shape. An empty tree stays empty.",
[[[4, -2, 7, None, 1]], [[]]], ["The new label for -2 is -2 + 1 + 4 + 7 = 10.", ""],
lambda: [[s] for s in search_trees()], search_limits, "O(n)", "O(h)",
"Which traversal meets the largest bin first?|Visit the search tree in reverse sorted order.|Keep a running total of the numbers already visited. Add the current number before storing its replacement.", """
total = 0
def visit(node):
    nonlocal total
    if node:
        visit(node.right)
        total += node.val
        node.val = total
        visit(node.left)
visit(root)
return root""", """
nodes = [root] if root else []
for n in nodes:
    nodes.extend(c for c in (n.left,n.right) if c)
values = sorted(n.val for n in nodes)
suffix = {}
amount = 0
for v in reversed(values):
    amount += v
    suffix[v] = amount
for n in nodes:
    n.val = suffix[n.val]
return root""", ("node.val = total", "node.val = total - node.val", "off_by_one"), **node)

problem("branch-temperature-gap", "maximum-difference-between-node-and-ancestor", depth, "medium", "root",
"Forks on a tree carry temperature readings. Compare a fork only with a different fork on the route from the root to it. Return the largest absolute difference between two readings in such a pair. If no pair exists, return 0.",
[[[8, 6, 12, -3]], [[0, -8, 9]]], ["The gap between 8 and -3 is 11.", "The siblings cannot form a pair."], trees, tree_limits,
"O(n)", "O(h)", "Which earlier readings could be farthest from the next one?|Carry the path minimum and maximum.|Update both extremes when entering a fork. The largest spread over all root-to-leaf routes is the answer.", """
def gap(node, low, high):
    if not node:
        return high - low
    low, high = min(low, node.val), max(high, node.val)
    return max(gap(node.left, low, high), gap(node.right, low, high))
return gap(root, root.val, root.val) if root else 0""", """
largest = 0
stack = [(root, [])] if root else []
while stack:
    n, earlier = stack.pop()
    for v in earlier:
        largest = max(largest, abs(n.val-v))
    for c in (n.left,n.right):
        if c:
            stack.append((c, earlier+[n.val]))
return largest""", ("high - low", "abs(high) - abs(low)", "misread"), **one)

problem("hanging-columns", "vertical-order-traversal-of-a-binary-tree", levels, "hard", "root",
"A hanging sign places its root in column 0. Each left child is one column left of its parent and each right child one column right. Return one list of values per occupied column, ordered from left to right. Within a column read top to bottom. At the same depth and column, read smaller values first and keep duplicates. An empty sign gives [].",
[[[5, 4, 7, None, 9, 2]], [[]]], ["The middle column reads 5, then 2 and 9 at the same depth.", ""], trees, tree_limits,
"O(n log n)", "O(n)", "What breaks a tie between signs at the same spot?|Group by column during a level-order traversal.|Within each level collect values by column and sort each tied group. Append each group to that column's running list.", """
columns = defaultdict(list)
row = [(root, 0)] if root else []
while row:
    ties = defaultdict(list)
    following = []
    for node, col in row:
        ties[col].append(node.val)
        if node.left:
            following.append((node.left, col-1))
        if node.right:
            following.append((node.right, col+1))
    for col, values in ties.items():
        columns[col].extend(sorted(values))
    row = following
return [columns[col] for col in sorted(columns)]""", """
records = []
def visit(n, x, y):
    if n:
        records.append((x,y,n.val))
        visit(n.left,x-1,y+1)
        visit(n.right,x+1,y+1)
visit(root,0,0)
return [[v for x,y,v in group] for col,group in groupby(sorted(records), key=lambda p:p[0])]""", ("extend(sorted(values))", "extend(values)", "wrong_order"), **one)


problem("junction-ring", "all-nodes-distance-k-in-binary-tree", levels, "medium", "root, start, steps",
"Start at the fork labelled `start` in a nonempty binary tree with distinct integer labels. Return the labels of forks whose shortest route from that fork uses exactly `steps` edges. Travel can go to a parent or a child. Return labels in increasing order, or [] if there are none.",
[[[8, 3, 1, 4, 2, None, 9], 3, 2], [[6], 6, 0]], ["Only 1 is two edges from 3.", ""],
lambda: [[s, v[-1], i%5] for i,(s,v) in enumerate(distinct_cases())], tree_limits + ["0 <= steps <= 8191. The start label exists."],
"O(n + k log k) for k returned labels", "O(n)", "How could you walk back to a parent?|Record parents, then search outward by level.|Start a frontier at the named fork. Exclude visited forks and advance the frontier once per edge.", """
parents = {root: None}
queue = [root]
for node in queue:
    if node.val == start:
        origin = node
    for child in (node.left, node.right):
        if child:
            parents[child] = node
            queue.append(child)
frontier = [origin]
seen = {origin}
for distance in range(steps):
    following = []
    for node in frontier:
        for other in (node.left, node.right, parents[node]):
            if other and other not in seen:
                following.append(other)
                seen.add(other)
    frontier = following
    if not frontier:
        break
return sorted(n.val for n in frontier)""", """
paths = {}
def walk(n, path):
    if n:
        paths[n.val] = path
        walk(n.left,path+'L')
        walk(n.right,path+'R')
walk(root,'')
source = paths[start]
result = []
for label,path in paths.items():
    common = 0
    for a,b in zip(source,path):
        if a != b:
            break
        common += 1
    if len(source)+len(path)-2*common == steps:
        result.append(label)
return sorted(result)""", ("node.right, parents[node]", "node.right, None", "misread"), kinds=["tree",None,None])


def crate_cases():
    result = []
    for s in shapes():
        n = sum(v is not None for v in s)
        counts = [0]*n
        for _ in range(n):
            counts[r(0,n-1)] += 1
        it = iter(counts)
        result.append([[next(it) if x is not None else None for x in s]])
    return result + [[[0,0,3]], [[0,4,0,None,0]]]


problem("one-crate-per-stop", "distribute-coins-in-binary-tree", tdp, "medium", "root",
"Each stop in a binary tree holds a nonnegative number of crates. There are exactly as many crates as stops. Moving one crate across one parent-child edge costs one move in either direction. Return the fewest moves needed to leave exactly one crate at each stop. An empty tree needs 0 moves.",
[[[0, 0, 3]], [[1, 1]]], ["Send two crates up from the right stop and one down to the left.", ""], crate_cases,
["At most 8191 stops and 120 levels."], "O(n)", "O(h)",
"What must cross the only edge out of a subtree?|Compute each subtree's surplus.|Keep one crate per stop, then pass the net balance up. Its absolute value counts the moves across that edge.", """
moves = 0
def balance(node):
    nonlocal moves
    if not node:
        return 0
    left, right = balance(node.left), balance(node.right)
    moves += abs(left) + abs(right)
    return node.val - 1 + left + right
balance(root)
return moves""", """
def count(n):
    if not n:
        return 0,0
    a,b = count(n.left)
    c,d = count(n.right)
    return a+c+1,b+d+n.val
queue = [root] if root else []
cost = 0
for n in queue:
    for c in (n.left,n.right):
        if c:
            stops,crates = count(c)
            cost += abs(stops-crates)
            queue.append(c)
return cost""", ("abs(left) + abs(right)", "abs(left + right)", "misread"), **one)

problem("alternating-turns", "longest-zigzag-path-in-a-binary-tree", tdp, "medium", "root",
"A trail may start at any fork of a binary tree and go downward. After taking a left child it must take a right child next, and after a right child it must take a left child next. It may stop at any time. Return the largest number of edges on one such trail, or 0 if the tree has no edges.",
[[[2, 3, None, 4, None, None, 5, 6]], [[3, None, 1, None, 7]]], ["Starting at 3 allows left, right, left.", "Two right steps cannot be taken in succession."], trees, tree_limits,
"O(n)", "O(h)", "Which information depends on the first direction?|Track two path lengths per subtree.|A left step can continue with the right-first length at its child. Keep the best length found anywhere.", """
best = 0
def lengths(node):
    nonlocal best
    if not node:
        return -1, -1
    left = 1 + lengths(node.left)[1]
    right = 1 + lengths(node.right)[0]
    best = max(best, left, right)
    return left, right
lengths(root)
return best""", """
queue = [root] if root else []
best = 0
for n in queue:
    queue.extend(c for c in (n.left,n.right) if c)
    for direction in (0,1):
        steps = 0
        p = n
        while True:
            p = p.right if direction else p.left
            if not p:
                break
            steps += 1
            direction = 1-direction
        best = max(best,steps)
return best""", ("lengths(node.left)[1]", "lengths(node.left)[0]", "misread"), **one)


topic = "dynamic-programming"
linear = "linear-dp"
grid = "grid-dp"
knap = "knapsack"
interval = "interval-dp"
texts = "two-text-dp"
state = "state-dp"


def arrays(lo, hi, big=6000):
    return [[[]], [[lo]], [[hi]], [[hi,hi]], [[lo,hi,lo]], [[hi]*6],
            [list(range(lo,min(hi,lo+10)+1))]] + [
        [[r(lo,hi) for _ in range(n)]] for n in (5, 8, 12, 19, big)]


def grids(lo, hi, big=90):
    return [[[]], [[[lo]]], [[[hi]]], [[[lo,hi,hi,lo]]], [[[hi],[lo],[hi]]]] + [
        [[[r(lo,hi) for _ in range(w)] for _ in range(h)]]
        for h,w in [(2,3),(4,2),(4,4),(5,7),(9,6),(big,big)]]


def strings(alphabet, big):
    return [[""], [alphabet[0]], [alphabet[-1]], [alphabet[0]*5], [alphabet[:2]*4],
            [alphabet[::-1]]] + [
        [''.join(random.choices(alphabet,k=n))] for n in (3,6,9,14,21,big)]


problem("gallery-strides", "climbing-stairs", linear, "easy", "height",
"A gallery staircase has `height` steps. From the floor, each stride climbs exactly one or two steps. Return the number of ordered stride sequences that land exactly at the top. At height 0, the empty sequence counts once.",
[[4], [0]], ["The sequences are 1111, 112, 121, 211 and 22.", ""],
lambda: [[n] for n in (1,2,3,5,7,8,12,21,33,45)], ["0 <= height <= 45"], "O(height)", "O(1)",
"How long could the last stride be?|Add the counts from the two preceding steps.|Start with one way to stand on the floor. Carry just the most recent two counts as you climb.", """
previous, current = 0, 1
for step in range(height):
    previous, current = current, previous + current
return current""", """
return sum(math.comb(height-twos, twos) for twos in range(height//2+1))""", ("previous, current = 0, 1", "previous, current = 1, 1", "wrong_start"))

problem("lantern-circle", "house-robber-ii", linear, "medium", "gains",
"Lantern stalls form a circle in the order of `gains`. Choose stalls to visit for their listed gains. You cannot visit two distinct neighboring stalls, including the first and last. Return the greatest total gain. A single stall can be visited, and an empty circle earns 0.",
[[[7, 1, 2, 8]], [[6]]], ["The best pair is the second and fourth stalls, or the first and third. Both earn 9.", ""],
lambda: arrays(0,80), ["0 <= number of stalls <= 6000", "Gains are integers from 0 to 80."],
"O(n)", "O(1)", "Can a valid visit include both ends of the list?|Solve two linear selection problems.|Exclude the first stall in one run and the last in the other. At each stall compare skipping it with adding it to the best total two positions back.", """
if len(gains) <= 1:
    return sum(gains)
def line(lo, hi):
    older = best = 0
    for i in range(lo, hi):
        older, best = best, max(best, older + gains[i])
    return best
return max(line(1, len(gains)), line(0, len(gains)-1))""", """
if not gains:
    return 0
states = {(False,False):0, (True,True):gains[0]}
for gain in gains[1:]:
    following = {}
    for (first,last),total in states.items():
        for take in (False,True):
            if take and last:
                continue
            key = first,take
            following[key] = max(following.get(key,0),total+gain*take)
    states = following
return max(v for (first,last),v in states.items() if len(gains)==1 or not(first and last))""", ("line(0, len(gains)-1)", "line(0, len(gains))", "off_by_one"))

problem("closed-paving", "unique-paths-ii", grid, "medium", "yard",
"A courier crosses the rectangular grid `yard` from its top-left tile to its bottom-right tile, stepping one tile right or down. A 1 marks a closed tile and a 0 an open tile. Return the number of different routes through open tiles only. Return 0 for an empty yard, a closed endpoint, or an unreachable exit.",
[[[[0, 0, 1], [0, 0, 0]]], [[[1]]]], ["Two routes reach the middle tile in the bottom row, then continue right.", ""],
lambda: grids(0,1) + [[[[0]*65 for _ in range(65)]]], ["Up to 90 rows and 90 columns."], "O(rows × columns)", "O(columns)",
"Which neighbors can lead into an open tile?|Count paths one row at a time.|A closed tile resets its count to zero. An open tile takes the total from above and from its left.", """
if not yard:
    return 0
ways = [0] * len(yard[0])
ways[0] = 1
for row in yard:
    for j, closed in enumerate(row):
        if closed:
            ways[j] = 0
        elif j:
            ways[j] += ways[j-1]
return ways[-1]""", """
@cache
def routes(i,j):
    if i == len(yard) or j == len(yard[0]) or yard[i][j]:
        return 0
    if (i,j) == (len(yard)-1,len(yard[0])-1):
        return 1
    return routes(i+1,j) + routes(i,j+1)
return routes(0,0)""", ("ways[j] = 0", "pass", "misread"))

problem("tile-tolls", "minimum-path-sum", grid, "medium", "tolls",
"A cart enters the top-left tile of the rectangular grid `tolls` and leaves from the bottom-right tile. Each move goes one tile right or down. Pay the listed toll at every visited tile, including both ends. Return the least total toll. An empty grid costs 0.",
[[[[5, 8, 1], [2, 1, 4]]], [[[6]]]], ["Going down first costs 5 + 2 + 1 + 4 = 12.", ""], lambda: grids(0,30),
["Up to 90 rows and 90 columns. Tolls are integers from 0 to 30."], "O(rows × columns)", "O(columns)",
"Which two routes might enter a tile?|Use minimum-cost grid DP.|Keep the cheapest cost to the tile above in each column. Compare that with the updated cost immediately to the left.", """
if not tolls:
    return 0
cost = [inf] * len(tolls[0])
cost[0] = 0
for row in tolls:
    for j, toll in enumerate(row):
        left = cost[j-1] if j else inf
        cost[j] = toll + min(cost[j], left)
return cost[-1]""", """
if not tolls:
    return 0
queue = [(tolls[0][0],0,0)]
seen = set()
while queue:
    cost,i,j = heappop(queue)
    if (i,j) in seen:
        continue
    seen.add((i,j))
    if (i,j) == (len(tolls)-1,len(tolls[0])-1):
        return cost
    for a,b in ((i+1,j),(i,j+1)):
        if a < len(tolls) and b < len(tolls[0]):
            heappush(queue,(cost+tolls[a][b],a,b))""", ("cost[0] = 0", "cost[0] = tolls[0][0]", "wrong_start"))

problem("balanced-parcels", "partition-equal-subset-sum", knap, "medium", "weights",
"Divide all parcels in `weights` between two baskets so their total weights match. Each parcel goes into exactly one basket. Either basket may be empty. Return True if such a division exists, otherwise False.",
[[[3, 4, 5, 6]], [[2, 2, 6]]], ["3 and 6 balance 4 and 5.", "Neither basket can total 5."],
lambda: arrays(1,30,400) + [[[1,2,5]]], ["At most 400 parcels. Each weight is an integer from 1 to 30."],
"O(n × S) time bound for total weight S", "O(S) bits", "What weight must each basket reach?|Track possible subset sums with a bitset.|Bit zero starts set. For each parcel, shift a copy by its weight and combine it with the old possibilities.", """
total = sum(weights)
if total % 2:
    return False
possible = 1
for weight in weights:
    # Shift a snapshot so each parcel is used only once.
    possible |= possible << weight
return bool(possible & (1 << (total // 2)))""", """
if sum(weights)%2:
    return False
goal = sum(weights)//2
sums = {0}
for w in weights:
    sums |= {s+w for s in sums if s+w <= goal}
    if goal in sums:
        return True
return goal in sums""", ("if total % 2:", "if False:", "misread"))

problem("foldable-inscription", "longest-palindromic-subsequence", interval, "medium", "letters",
"A sign maker may erase letters from `letters` without moving the remaining ones. Return the greatest number of letters that can remain while reading the same forwards and backwards. The letters kept need not be adjacent. Empty text gives 0.",
[["lacbal"], [""]], ["Keeping labal would need a second a before the final l. Keeping laal instead gives length 4.".replace("Keeping labal would need a second a before the final l. Keeping laal instead gives length 4.", "Keep l, a, c, a, l for length 5."), ""],
lambda: strings("abcd",520), ["0 <= len(letters) <= 520. Only lowercase English letters occur."],
"O(n²)", "O(n)", "How do matching end letters affect the inside?|Solve progressively larger intervals.|Keep one row of interval lengths. Save the old diagonal entry before overwriting it so a matching pair can surround that inner result.", """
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
return length[-1] if length else 0""", """
row = [0]*(len(letters)+1)
for ch in reversed(letters):
    new = [0]
    for j,other in enumerate(letters):
        new.append(row[j]+1 if ch==other else max(new[-1],row[j+1]))
    row = new
return row[-1]""", ("2 + diagonal", "2 + old", "wrong_structure"))

problem("mirror-stamps", "palindromic-substrings", interval, "medium", "strip",
"A stamp cutter can take any nonempty contiguous section of the letter strip `strip`. Count the sections that read the same backwards. Count different start or end positions separately even when their text is identical. An empty strip gives 0.",
[["boob"], ["aaa"]], ["Four single letters, oo and boob give six sections.", "Three singles, two pairs and one triple qualify."],
lambda: strings("abc",1800) + [["z"*1800]], ["0 <= len(strip) <= 1800. Only lowercase English letters occur."],
"O(n²)", "O(1)", "Where is the middle of a mirrored section?|Expand around odd and even centers.|Each center can grow while the two outer letters agree. Count each successful expansion once.", """
count = 0
for center in range(2*len(strip)-1):
    left, right = center//2, (center+1)//2
    while left >= 0 and right < len(strip) and strip[left] == strip[right]:
        count += 1
        left -= 1
        right += 1
return count""", """
previous = set()
total = 0
for end,ch in enumerate(strip):
    starts = {end}
    if end and strip[end-1] == ch:
        starts.add(end-1)
    starts.update(i-1 for i in previous if i and strip[i-1] == ch)
    total += len(starts)
    previous = starts
return total""", ("range(2*len(strip)-1)", "range(0, 2*len(strip)-1, 2)", "wrong_loop"))


problem("market-booth-fee", "best-time-to-buy-and-sell-stock-with-transaction-fee", state, "medium", "prices, fee",
"A booth lists one price per day in `prices`. Start with no item. Each day you may buy one item if empty, sell your held item, or wait. Pay `fee` on each sale. You may trade repeatedly and must finish empty. Return the largest profit, including 0 for making no trades.",
[[[2, 6, 5, 9], 3], [[7, 6], 0]], ["Buy at 2 and sell at 9. After the fee the profit is 4.", ""],
lambda: [[a, r(0,6)] for a, in arrays(1,50)], ["At most 6000 days. Prices are integers from 1 to 50 and fees from 0 to 20."],
"O(n)", "O(1)", "What can you be holding at day's end?|Track the best cash in two holding states.|An empty booth can wait or sell yesterday's item. A booth holding stock can wait or buy using yesterday's empty-state cash.", """
empty, holding = 0, -inf
for price in prices:
    empty, holding = max(empty, holding+price-fee), max(holding, empty-price)
return empty""", """
# Greedily extend the current profitable run until a dip justifies another fee.
if not prices:
    return 0
effective = prices[0]+fee
profit = 0
for price in prices[1:]:
    if price+fee < effective:
        effective = price+fee
    elif price > effective:
        profit += price-effective
        effective = price
return profit""", ("holding+price-fee", "holding+price", "misread"))

problem("limited-market-days", "best-time-to-buy-and-sell-stock-iv", state, "hard", "prices, limit",
"A trader sees one price per day in `prices`. Buy one item on one day and sell it on a later day to complete a trade. Finish each trade before starting the next, and take at most one action per day. Return the greatest total profit from at most `limit` completed trades. Skipping every trade earns 0.",
[[[8, 2, 7, 1, 6], 1], [[8, 2, 7, 1, 6], 2]], ["Either of the two five-unit gains fits the budget.", "Both gains fit."],
lambda: [[a,r(0,8)] for a, in arrays(1,60,1800)] + [[[3,9],0]], ["At most 1800 days, prices from 1 to 60, and 0 <= limit <= 20."],
"O(n × limit)", "O(limit)", "What changes when a sale uses up a trade?|Index trading states by trade budget.|For each budget track the best balance while holding and while empty. Process larger budgets first so buys use the previous day's balance.", """
cash = [0]*(limit+1)
held = [-inf]*(limit+1)
for price in prices:
    for k in range(limit,0,-1):
        cash[k] = max(cash[k], held[k]+price)
        held[k] = max(held[k], cash[k-1]-price)
return cash[limit]""", """
previous = [0]*(len(prices)+1)
for _ in range(limit):
    row = [0]
    for day, price in enumerate(prices):
        best = row[-1]
        for buy in range(day):
            best = max(best, previous[buy]+price-prices[buy])
        row.append(best)
    previous = row
return previous[-1]""", ("range(limit,0,-1)", "range(limit,1,-1)", "off_by_one"))

problem("numbered-coupons", "delete-and-earn", linear, "medium", "coupons",
"Each coupon shows a positive integer. Redeeming a coupon marked v earns v points and discards every remaining coupon marked v-1 or v+1. Other coupons marked v can still be redeemed. Choose the redemption order to maximize your points and return that total. An empty wallet earns 0.",
[[[4, 4, 5, 6]], [[3, 3]]], ["Redeem both fours and the six for 14.", ""], lambda: arrays(1,100),
["Up to 6000 coupons with integer values from 1 to 100."], "O(n + u log u) for u distinct values", "O(u)",
"Once you redeem a value, why leave any copies unused?|Group equal coupons and solve along the sorted values.|Only consecutive numbers conflict. Compare taking the whole group with keeping the best total so far.", """
counts = Counter(coupons)
previous = None
older = best = 0
for value in sorted(counts):
    base = older if previous == value-1 else best
    older, best = best, max(best, base + value*counts[value])
    previous = value
return best""", """
points = [0]*(max(coupons,default=0)+1)
for v in coupons:
    points[v] += v
@cache
def choose(v):
    if v >= len(points):
        return 0
    return max(choose(v+1),points[v]+choose(v+2))
return choose(1)""", ("value*counts[value]", "value", "wrong_duplicates"))

problem("square-cut-order", "perfect-squares", linear, "medium", "area",
"A workshop orders square sheets with positive integer side lengths. Their areas must add up to exactly `area` square units. Any side length can be ordered several times. Return the fewest sheets needed. Area 0 needs none.",
[[18], [7]], ["Two sheets with side 3 supply 18.", "One area-4 sheet and three area-1 sheets supply 7."],
lambda: [[n] for n in (0,1,2,3,4,8,15,23,49,99,237,8000)], ["0 <= area <= 8000"],
"O(area × sqrt(area))", "O(area)", "What could be the area of the final sheet?|Build minimum counts for smaller totals.|Try every square that fits the current total. Add one to the best count for what remains.", """
squares = [s*s for s in range(1, math.isqrt(area)+1)]
best = [0] + [area]*area
for square in squares:
    for total in range(square, area+1):
        best[total] = min(best[total], 1+best[total-square])
return best[area]""", """
front = {area}
seen = set(front)
steps = 0
while 0 not in front:
    following = {v-s*s for v in front for s in range(1,math.isqrt(v)+1)}
    front = following-seen
    seen.update(front)
    steps += 1
return steps""", ("range(square, area+1)", "range(area, square-1, -1)", "wrong_loop"))

problem("two-ink-labels", "ones-and-zeroes", knap, "medium", "labels, pale, dark",
"Print as many labels from `labels` as possible. Each 0 in a label uses one unit of pale ink, each 1 one unit of dark ink. You have `pale` and `dark` units available. Each list entry can be printed once, even when texts repeat. Return the greatest number of whole labels you can print, or 0 if none fit.",
[[["01","0","11","0"], 2, 2], [["1"], 0, 0]], ["Both single zeros and the double one fit, for three labels.", ""],
lambda: [[[''.join(random.choices('01',k=r(1,7))) for _ in range(n)],r(0,15),r(0,15)] for n in (0,1,2,3,4,5,7,9,14,22,350)] + [[["0"],4,4]],
["At most 350 nonempty binary labels, each at most 12 characters. Each ink budget is from 0 to 25."],
"O(total characters + n × (pale+1) × (dark+1))", "O((pale+1) × (dark+1))",
"How many budgets does a choice consume?|Use a two-budget knapsack.|For each label, update both budgets from large to small. This keeps the entry from supplying itself twice.", """
best = [[0]*(dark+1) for _ in range(pale+1)]
for label in labels:
    zeros = label.count('0')
    ones = len(label)-zeros
    for a in range(pale, zeros-1, -1):
        for b in range(dark, ones-1, -1):
            best[a][b] = max(best[a][b], 1+best[a-zeros][b-ones])
return best[pale][dark]""", """
states = {(0,0):0}
for label in labels:
    following = states.copy()
    for (used,ink),count in states.items():
        key = used+label.count('0'), ink+label.count('1')
        if key[0]<=pale and key[1]<=dark:
            following[key] = max(following.get(key,0),count+1)
    states = following
return max(states.values())""", ("range(pale, zeros-1, -1)", "range(zeros, pale+1)", "wrong_loop"))

problem("clay-lump-duels", "last-stone-weight-ii", knap, "medium", "lumps",
"Choose any two clay lumps and press them against each other. Two equal weights disappear. Otherwise replace the pair with one lump weighing their absolute difference. Continue until at most one lump remains. Return the least final weight you can achieve, using 0 when no lump remains.",
[[[6, 4, 5]], [[8, 8]]], ["Press 6 against 4, then 2 against 5, leaving 3.", ""],
lambda: arrays(1,40,600), ["At most 600 positive integer weights, each at most 40."],
"O(n × S) time bound for total weight S", "O(S) bits",
"Can a final weight be described as a difference between group totals?|Find the closest partition using subset sums.|Track the sums achievable by putting each lump in one group or the other. Choose the reachable sum nearest half the total.", """
reachable = 1
total = sum(lumps)
for lump in lumps:
    reachable |= reachable << lump
half = total//2
below = reachable & ((1 << (half+1))-1)
best = below.bit_length()-1
return total-2*best""", """
differences = {0}
for weight in lumps:
    differences = {x for gap in differences for x in (gap+weight,abs(gap-weight))}
return min(differences)""", ("return total-2*best", "return total-best", "wrong_return"))

problem("matching-machine-runs", "maximum-length-of-repeated-subarray", texts, "medium", "first, second",
"Two machines log integer codes in `first` and `second`. Find the longest uninterrupted run of codes that occurs in both logs in the same order. Return its length. Runs may start at different positions. Return 0 if there is no shared code.",
[[[3, 1, 8, 2], [6, 1, 8, 5]], [[2, 5, 4], [2, 4]]], ["Both logs contain the run 1, 8.", "The two shared values do not form a shared run."],
lambda: [[a, [r(0,5) for _ in range(len(a)+2)]] for a, in arrays(0,5,650)] + [[[2],[]]],
["Each log has at most 700 integer codes from 0 to 100."], "O(nm)", "O(m)",
"How long is the shared run ending at a particular pair of positions?|Keep lengths of common suffixes.|A match extends the previous diagonal suffix by one. A mismatch resets it to zero.", """
lengths = [0]*(len(second)+1)
best = 0
for code in first:
    for j in range(len(second),0,-1):
        lengths[j] = lengths[j-1]+1 if code == second[j-1] else 0
        best = max(best,lengths[j])
return best""", """
best = 0
for offset in range(1-len(second),len(first)):
    run = 0
    for i in range(max(0,offset),min(len(first),len(second)+offset)):
        run = run+1 if first[i] == second[i-offset] else 0
        best = max(best,run)
return best""", ("else 0", "else lengths[j]", "misread"))

problem("stencil-filter", "wildcard-matching", texts, "hard", "label, stencil",
"A shelf filter must match the entire lowercase `label` against `stencil`. A lowercase letter matches itself, ? matches exactly one letter, and * matches any sequence of letters, including none. Return True if the whole label matches, otherwise False. Both strings may be empty.",
[["cedar", "c*?r"], ["mint", "*in"]], ["The star can cover ed and the question mark can cover a.", "There is still a t after in."],
lambda: [["",""],["","**"],["","?"],["a",""],["ab","a**b"],["bb","*?"],["abac","?*a?"],["abc","*b*?"],["aa","a"],["ab"*350,"*ab"*150+"*"],["a"*700,"*a"*90+"b"]],
["Each string has at most 700 characters."], "O(len(label) × len(stencil))", "O(len(stencil))",
"What can the final star consume?|Track matches of pairs of prefixes.|A star can disappear or consume the latest letter while staying active. A literal or question mark must extend a match of both shorter prefixes.", """
row = [True]
for token in stencil:
    row.append(row[-1] and token == '*')
for ch in label:
    new = [False]
    for j, token in enumerate(stencil):
        if token == '*':
            new.append(new[-1] or row[j+1])
        else:
            new.append(row[j] and token in (ch,'?'))
    row = new
return row[-1]""", """
i = j = 0
star = -1
end = 0
while i < len(label):
    if j < len(stencil) and stencil[j] in ('?',label[i]):
        i += 1
        j += 1
    elif j < len(stencil) and stencil[j] == '*':
        star = j
        end = i
        j += 1
    elif star >= 0:
        end += 1
        i,j = end,star+1
    else:
        return False
return all(c=='*' for c in stencil[j:])""", ("new[-1] or row[j+1]", "row[j+1]", "missed_empty"))

problem("nested-print-frames", "russian-doll-envelopes", linear, "hard", "frames",
"Each print frame in `frames` is [width, height]. Fit frames inside one another without rotating them. Both dimensions of each inner frame must be strictly smaller than those of the next outer frame. Return the largest number in one nested stack, or 0 for no frames.",
[[[[3, 5], [3, 7], [4, 6], [6, 8]]], [[[2, 5], [5, 2]]]], ["Use the 3 by 5, 4 by 6 and 6 by 8 frames.", ""],
lambda: [[[[r(1,80),r(1,80)] for _ in range(n)]] for n in (0,1,2,3,4,6,11,22,50,6500)] + [[[[2,2],[2,3],[2,4]]]],
["At most 6500 frames. Both dimensions are integers from 1 to 10000."], "O(n log n)", "O(n)",
"How should frames with the same width be ordered?|Reduce nesting to increasing subsequence length.|Sort by width ascending and break width ties by decreasing height. Maintain the smallest possible final height for each stack size.", """
tails = []
for width,height in sorted(frames,key=lambda f:(f[0],-f[1])):
    i = bisect.bisect_left(tails,height)
    if i == len(tails):
        tails.append(height)
    else:
        tails[i] = height
return len(tails)""", """
ordered = sorted(frames)
best = []
for i,(w,h) in enumerate(ordered):
    best.append(1+max((best[j] for j in range(i) if ordered[j][0]<w and ordered[j][1]<h),default=0))
return max(best,default=0)""", ("(f[0],-f[1])", "(f[0],f[1])", "wrong_order"))

problem("growing-name-tags", "longest-string-chain", linear, "medium", "tags",
"Build a chain from the words in `tags`. To move to the next word, insert exactly one lowercase letter anywhere in the current word, keeping the old letters in order. The resulting word must also appear in the list. Return the most words in a chain, counting both ends. An empty list gives 0.",
[[["tin","in","thin","thins","it"]], [["ab","ba","ba"]]], ["in, tin, thin, thins is a chain of four.", "Equal lengths cannot follow one another."],
lambda: [[[''.join(random.choices('abcd',k=r(1,9))) for _ in range(n)]] for n in (0,1,2,3,5,7,10,20,45,3500)] + [[["a","aa","aa","baa","baab"]]],
["At most 3500 nonempty lowercase words of at most 16 letters each."], "O(n log n + nL²) for maximum word length L", "O(nL)",
"What would the preceding word look like?|Process shorter words before longer ones.|Try deleting each position of a word. Look up the best chain ending at the resulting shorter word.", """
best = {}
for word in sorted(tags,key=len):
    best[word] = 1 + max(best.get(word[:i]+word[i+1:],0) for i in range(len(word)))
return max(best.values(),default=0)""", """
by_length = defaultdict(list)
for word in set(tags):
    by_length[len(word)].append(word)
@cache
def grow(word):
    sizes = [1]
    for other in by_length[len(word)+1]:
        stream = iter(other)
        if all(c in stream for c in word):
            sizes.append(1+grow(other))
    return max(sizes)
return max((grow(w) for w in tags),default=0)""", ("range(len(word))", "range(1)", "wrong_loop"))


problem("downhill-dyes", "minimum-falling-path-sum", grid, "medium", "dyes",
"A drop starts in any column of the first row of the rectangular grid `dyes`. Each step goes to the next row in the same column or one column to either side, staying inside the grid. Add the signed dye value of every visited cell. Return the smallest total on reaching the last row. An empty grid gives 0.",
[[[[6, -2, 8], [4, 3, -5], [-7, 2, 9]]], [[[-3, 2]]]], ["Take -2, 3 and -7 for a total of -6.", ""],
lambda: grids(-20,20), ["Up to 90 rows and 90 columns. Values are integers from -20 to 20."],
"O(rows × columns)", "O(columns)", "Which previous cells can feed this column?|Carry minimum costs from row to row.|For each column, take the least valid predecessor cost. Add the new cell and keep the least final-row cost.", """
if not dyes:
    return 0
costs = dyes[0][:]
for row in dyes[1:]:
    costs = [v+min(costs[max(0,j-1):j+2]) for j,v in enumerate(row)]
return min(costs)""", """
if not dyes:
    return 0
@cache
def drop(i,j):
    if not 0 <= j < len(dyes[0]):
        return inf
    if i == len(dyes)-1:
        return dyes[i][j]
    return dyes[i][j]+min(drop(i+1,j+k) for k in (-1,0,1))
return min(drop(0,j) for j in range(len(dyes[0])))""", ("j-1):j+2", "j-1):j+1", "off_by_one"))

problem("kiln-entry-passes", "minimum-cost-for-tickets", linear, "medium", "days, prices",
"A potter must enter the kiln on the distinct calendar days in `days`, listed in increasing order. The three prices in `prices` buy passes for 1, 7 and 30 consecutive calendar days, respectively. A pass bought on day d covers that day through d + duration - 1. Passes may overlap. Return the least total cost to cover all required days, or 0 for no visits.",
[[[2, 8, 9], [4, 6, 20]], [[1, 30], [5, 9, 8]]], ["A single-day pass and a seven-day pass cost 10 together.", "One thirty-day pass covers both visits."],
lambda: [[sorted(random.sample(range(1,3001),n)),[r(1,6),r(4,18),r(8,38)]] for n in (0,1,2,3,5,9,17,30,80,2500)] + [[[3,10],[5,6,20]]],
["Days are integers from 1 to 3000. All three prices are integers from 1 to 100."],
"O(n log n)", "O(n)", "What is the first uncovered visit after a pass expires?|Solve suffixes of the visit list.|Start each candidate pass on the first required day of the suffix. Find the next uncovered visit by binary search.", """
best = [0]*(len(days)+1)
for i in range(len(days)-1,-1,-1):
    best[i] = min(price+best[bisect.bisect_left(days,days[i]+length)]
                  for price,length in zip(prices,(1,7,30)))
return best[0]""", """
visits = set(days)
paid = [0]
for day in range(1,max(days,default=0)+1):
    cost = paid[-1]
    if day in visits:
        cost = min(paid[max(0,day-span)]+p for span,p in zip((1,7,30),prices))
    paid.append(cost)
return paid[-1]""", ("days[i]+length)", "days[i]+length+1)", "off_by_one"))

problem("lamp-charge-route", "dungeon-game", grid, "hard", "changes",
"A lamp crosses the rectangular grid `changes` from top left to bottom right, moving right or down. On entering each cell, including both ends, add its signed value to the charge. Choose a route and the smallest positive integer starting charge that keeps the charge at least 1 before entry and after every change. Return that starting charge. For an empty grid return 1.",
[[[[-3, 8], [-1, -6]]], [[[7, -10]]]], ["Start with 4 and go right. The charge becomes 1, then 9, then 3.", ""],
lambda: grids(-20,20), ["Up to 90 rows and 90 columns. Changes are integers from -20 to 20."],
"O(rows × columns)", "O(columns)", "Can the final charge alone tell whether the lamp went out?|Work backwards with minimum required charge.|Choose the cheaper reachable exit from the current cell. Undo the cell's change, keeping the entry requirement at least one.", """
if not changes:
    return 1
width = len(changes[0])
need = [inf]*(width+1)
need[width-1] = 1
for row in reversed(changes):
    for j in range(width-1,-1,-1):
        need[j] = max(1,min(need[j],need[j+1])-row[j])
return need[0]""", """
if not changes:
    return 1
def survives(start):
    row = [0]*len(changes[0])
    row[0] = start
    for line in changes:
        for j,v in enumerate(line):
            before = max(row[j],row[j-1] if j else 0)
            row[j] = max(0,before+v) if before else 0
    return row[-1]>0
lo,hi = 1,1+sum(-min(v,0) for row in changes for v in row)
while lo<hi:
    mid = (lo+hi)//2
    if survives(mid):
        hi = mid
    else:
        lo = mid+1
return lo""", ("max(1,min", "max(0,min", "off_by_one"))

problem("mirror-strip-cuts", "palindrome-partitioning-ii", interval, "hard", "strip",
"Cut the letter strip `strip` between letters so every piece reads the same forwards and backwards. Use the entire strip in order. Return the fewest cuts, counting cuts between pieces. An empty strip or a strip already mirrored needs 0 cuts.",
[["moonn"], ["level"]], ["Cut m | oo | nn, using two cuts.", ""],
lambda: strings("abcd",1100)+[["a"*1100]], ["At most 1100 lowercase English letters."],
"O(n²)", "O(n)", "If the last piece is mirrored, what remains to solve?|Combine prefix costs with palindrome centers.|Expand each odd and even center outward. A mirrored piece can extend the best partition of the prefix just before it.", """
pieces = list(range(len(strip)+1))
for center in range(len(strip)):
    for right in (center,center+1):
        left = center
        while left >= 0 and right < len(strip) and strip[left] == strip[right]:
            pieces[right+1] = min(pieces[right+1],pieces[left]+1)
            left -= 1
            right += 1
return max(0,pieces[-1]-1)""", """
cost = [0]
for end in range(1,len(strip)+1):
    best = end
    for start in range(end):
        part = strip[start:end]
        if part == part[::-1]:
            best = min(best,cost[start]+1)
    cost.append(best)
return max(0,cost[-1]-1)""", ("pieces[-1]-1", "pieces[-1]", "off_by_one"))

problem("steady-reading-chain", "longest-arithmetic-subsequence", linear, "medium", "readings",
"Keep some entries of `readings` in their original order. Consecutive kept values must differ by the same signed amount throughout the chain. The difference may be negative or zero. Return the largest number of entries you can keep. An empty list gives 0, and any single entry or pair is a valid chain.",
[[[9, 7, 8, 5, 3]], [[4, 4, 4]]], ["9, 7, 5, 3 drops by two each time.", ""],
lambda: arrays(-25,25,750), ["At most 750 integer readings from -25 to 25."],
"O(n²)", "O(n²)", "What besides its last position identifies an extendable chain?|Index each endpoint's best lengths by signed difference.|For each earlier endpoint, use its difference from the new value. Extend that chain or start a pair.", """
ends = [{} for _ in readings]
best = min(1,len(readings))
for j,value in enumerate(readings):
    for i in range(j):
        diff = value-readings[i]
        size = ends[i].get(diff,1)+1
        ends[j][diff] = max(ends[j].get(diff,0),size)
        best = max(best,size)
return best""", """
if not readings:
    return 0
span = max(readings)-min(readings)
answer = 1
for d in range(-span,span+1):
    lengths = {}
    for value in readings:
        lengths[value] = lengths.get(value-d,0)+1
        answer = max(answer,lengths[value])
return answer""", ("diff = value-readings[i]", "diff = abs(value-readings[i])", "misread"))

problem("end-tile-contest", "predict-the-winner", interval, "medium", "tiles",
"Two players take turns removing the leftmost or rightmost remaining tile from the row `tiles`. Add its value to the player's score. Both play to maximize their own final score and all tiles must be taken. Return True if the first player can finish with at least the second player's score, otherwise False. An empty row is a tie.",
[[[2, 9, 3]], [[4, 1, 2, 5]]], ["Whichever end goes first, the second player can take 9.", "The first player can take 5 and finish ahead."],
lambda: arrays(0,60,850), ["At most 850 tiles with integer scores from 0 to 60."],
"O(n²)", "O(n)", "How does the score advantage change when turns switch?|Track the current player's margin on each interval.|Taking an end earns its value and gives the opponent the shorter interval. Subtract that opponent's best margin and choose the better end.", """
if not tiles:
    return True
margin = tiles[:]
for left in range(len(tiles)-2,-1,-1):
    for right in range(left+1,len(tiles)):
        margin[right] = max(tiles[left]-margin[right],tiles[right]-margin[right-1])
return margin[-1] >= 0""", """
# After our pick, the opponent leaves us the less favorable of two intervals.
older, previous = [], tiles[:]
for width in range(2,len(tiles)+1):
    current = []
    for i in range(len(tiles)-width+1):
        j = i+width-1
        a,b,c = (older[i:i+3] if width>2 else (0,0,0))
        current.append(max(tiles[i]+min(b,c),tiles[j]+min(a,b)))
    older,previous = previous,current
return 2*(previous[0] if previous else 0) >= sum(tiles)""", ("margin[-1] >= 0", "margin[-1] > 0", "off_by_one"))


topic = "heap"
top = "top-k"
merge = "k-way-merge"
sweep = "event-sweep"


problem("counter-favourites", "top-k-frequent-words", top, "medium", "orders, count",
"Each entry in `orders` is the lowercase name of an item sold. Return the first `count` distinct names ranked by number of sales, highest first. Break ties by alphabetical order. If fewer names exist, return them all. A count of 0 gives [].",
[[["tea","bun","jam","tea","jam"], 2], [["lime"], 4]], ["Jam and tea each sold twice. jam comes first alphabetically.", ""],
lambda: [[random.choices(["fig","oat","pea","pie","rye","yam"],k=n),r(0,8)] for n in (0,1,2,3,4,6,8,15,60,8000)] + [[["x","a"],0]],
["At most 8000 orders. Names contain 1 to 16 lowercase English letters. 0 <= count <= 8000."],
"O(n + u log(k+1)) for u names and k = min(count,u), treating names as bounded", "O(u)",
"How should two equally common names be compared?|Select the smallest composite ranking keys with a heap.|Count sales first. Rank by negative sales and then by the name itself.", """
sales = Counter(orders)
return heapq.nsmallest(count,sales,key=lambda name:(-sales[name], name))""", """
groups = defaultdict(list)
for name in set(orders):
    groups[orders.count(name)].append(name)
ranked = []
for frequency in sorted(groups,reverse=True):
    ranked.extend(sorted(groups[frequency]))
return ranked[:count]""", ("-sales[name]", "sales[name]", "wrong_order"))

problem("ranked-glaze-trays", "kth-smallest-element-in-a-sorted-matrix", merge, "medium", "trays, rank",
"Glaze samples sit in a nonempty rectangular grid `trays`. Values never decrease from left to right or from top to bottom. Return the value in position `rank` if all samples were sorted together, counting positions from 1. Repeated values occupy separate positions. The rank is always valid.",
[[[[-4, 2, 2], [1, 2, 7]], 4], [[[8]], 1]], ["The first four values are -4, 1, 2, 2.", ""],
lambda: [[[[i*2+j//2-4 for j in range(w)] for i in range(h)], r(1,h*w)] for h,w in [(1,2),(3,1),(2,2),(3,4),(4,3),(5,5),(11,6),(9,13),(90,100)]] + [[[[2,2],[2,2]],4], [[[-3, 0], [4, 9]], 4]],
["1 to 100 rows and columns. Integer sample values from -10000 to 10000."],
"O(rows + rank log(rows+1))", "O(rows)",
"Where is each row's smallest unused sample?|Merge the sorted rows with a heap.|Keep one entry per nonempty remaining row. After removing a sample, push its right neighbor if present.", """
heap = [(row[0],i,0) for i,row in enumerate(trays)]
heapq.heapify(heap)
for step in range(rank):
    value,i,j = heapq.heappop(heap)
    if j+1 < len(trays[i]):
        heapq.heappush(heap,(trays[i][j+1],i,j+1))
return value""", """
lo,hi = trays[0][0],trays[-1][-1]
while lo<hi:
    mid = (lo+hi)//2
    if sum(bisect.bisect_right(row,mid) for row in trays) >= rank:
        hi = mid
    else:
        lo = mid+1
return lo""", ("range(rank)", "range(max(1,rank-1))", "off_by_one"))

problem("stall-upgrades", "ipo", top, "hard", "jobs, funds, limit",
"A stall owner starts with `funds` coins. Each entry of `jobs` is [required funds, profit]. You can complete a job if your current funds meet its requirement. The requirement is a threshold, and completing the job adds the full profit to your funds. Each entry is available once. Return the greatest final funds after at most `limit` jobs.",
[[[[3, 6], [1, 2], [2, 1]], 1, 2], [[[4, 7]], 3, 5]], ["Earn 2 on the second job, then 6 on the first, finishing with 9.", "No job is affordable."],
lambda: [[[[r(0,40),r(0,16)] for _ in range(n)],r(0,8),r(0,n+1)] for n in (0,1,2,3,4,6,9,15,31,5000)] + [[[[0,4]],0,0]],
["At most 5000 jobs. Requirements, profits and starting funds are integers from 0 to 10000. 0 <= limit <= 5001."],
"O(n log n)", "O(n)", "Can earning more now make any later job unavailable?|Use a heap of affordable profits.|Sort jobs by their thresholds and release them as funds grow. Each round take the largest released profit.", """
waiting = sorted(jobs)
ready = []
i = 0
for _ in range(limit):
    while i < len(waiting) and waiting[i][0] <= funds:
        heapq.heappush(ready,-waiting[i][1])
        i += 1
    if not ready:
        break
    funds -= heapq.heappop(ready)
return funds""", """
remaining = jobs[:]
for _ in range(limit):
    choices = [(gain,i) for i,(minimum,gain) in enumerate(remaining) if minimum<=funds]
    if not choices:
        break
    gain,i = max(choices)
    remaining.pop(i)
    funds += gain
return funds""", ("waiting[i][0] <= funds", "waiting[i][0] < funds", "off_by_one"))

problem("cheapest-kit-pairs", "find-k-pairs-with-smallest-sums", merge, "medium", "bases, caps, count",
"Two nondecreasing price lists give the bases and caps for a kit. Each index pair [i, j] uses base i and cap j, costing `bases[i] + caps[j]`. Rank all index pairs by cost, then by smaller i, then by smaller j. Indices start at 0. Return the first `count` index pairs, or all pairs if fewer exist. Equal prices at different indices are separate choices.",
[[[2, 2, 5], [1, 4], 4], [[], [7], 2]], ["The cost-6 pairs start with [0, 1] and [1, 1] before [2, 0].", ""],
lambda: [[sorted(r(0,30) for _ in range(n)),sorted(r(0,30) for _ in range(m)),k] for n,m,k in [(2,0,5),(1,1,0),(1,1,4),(2,3,7),(3,2,4),(4,4,8),(6,5,12),(14,8,17),(20,20,5),(1800,1800,75)]],
["Each price list has at most 1800 entries. Prices are integers from 0 to 10000. 0 <= count <= 500."],
"O(q + k log(q+1)) for q = min(len(bases), count) and k returned pairs", "O(q) plus output",
"What is the next pair for a fixed base?|Merge one sorted stream per base.|Seed the heap with each candidate base's first cap. On a pop, advance just that base to its next cap.", """
if not caps:
    return []
heap = [(bases[i]+caps[0],i,0) for i in range(min(count,len(bases)))]
heapq.heapify(heap)
pairs = []
while heap and len(pairs)<count:
    cost,i,j = heapq.heappop(heap)
    pairs.append([i,j])
    if j+1 < len(caps):
        heapq.heappush(heap,(bases[i]+caps[j+1],i,j+1))
return pairs""", """
# Neither index beyond the first count entries can enter the requested prefix.
candidates = [(a+b,i,j) for i,a in enumerate(bases[:count]) for j,b in enumerate(caps[:count])]
return [[i,j] for cost,i,j in sorted(candidates)[:count]]""", ("min(count,len(bases))", "min(1,count,len(bases))", "wrong_start"))


problem("rope-splice-bill", "minimum-cost-to-connect-sticks", top, "medium", "lengths",
"A rigger joins two ropes at a time. Each splice costs the sum of their lengths and makes one rope of that combined length. Return the least total cost to leave a single rope. With zero or one rope, no splice is needed and the cost is 0.",
[[[8, 3, 4, 2]], [[5, 5]]], ["Splice 2 + 3, then 4 + 5, then 8 + 9. The bill is 5 + 9 + 17 = 31.", ""],
lambda: arrays(1,100,12000), ["At most 12000 ropes. Lengths are positive integers up to 10000."],
"O(n log n)", "O(n)", "Which lengths should be charged repeatedly?|Use the two shortest available ropes first.|Keep the lengths in a min-heap. After each splice, charge its length and put the new rope back.", """
ropes = lengths[:]
heapq.heapify(ropes)
bill = 0
while len(ropes)>1:
    joined = heapq.heappop(ropes)+heapq.heappop(ropes)
    bill += joined
    heapq.heappush(ropes,joined)
return bill""", """
original = deque(sorted(lengths))
joined = deque()
def smallest():
    if original and (not joined or original[0]<=joined[0]):
        return original.popleft()
    return joined.popleft()
cost = 0
while len(original)+len(joined)>1:
    amount = smallest()+smallest()
    joined.append(amount)
    cost += amount
return cost""", ("bill += joined", "bill = joined", "wrong_return"))

problem("rehearsal-booths", "meeting-rooms-ii", sweep, "medium", "bookings",
"Each rehearsal in `bookings` needs one booth from its start time up to but excluding its end time. A booth can be reused at the exact time a rehearsal ends. Entries are [start, end] and may arrive in any order. Return the fewest booths that can serve every booking, or 0 for no bookings.",
[[[[5, 9], [1, 5], [3, 6]]], [[[2, 4], [2, 4], [4, 7]]]], ["At time 5 the first booth can change hands while the 3-to-6 rehearsal continues.", ""],
lambda: [[[[a,a+r(1,20)] for a in [r(0,100) for _ in range(n)]]] for n in (0,1,2,3,5,6,9,14,50,7500)] + [[[[1,2],[2,3]]]],
["At most 7500 bookings. Integer times satisfy 0 <= start < end <= 10000."],
"O(n log n)", "O(n)", "When can you reuse a booth?|Sweep starts with a heap of end times.|Release every rehearsal that has ended before adding the next booking. Record the highest number of occupied booths.", """
ends = []
peak = 0
for start,end in sorted(bookings):
    while ends and ends[0] <= start:
        heapq.heappop(ends)
    heapq.heappush(ends,end)
    peak = max(peak,len(ends))
return peak""", """
events = Counter()
for a,b in bookings:
    events[a] += 1
    events[b] -= 1
active = peak = 0
for moment in sorted(events):
    active += events[moment]
    peak = max(peak,active)
return peak""", ("ends[0] <= start", "ends[0] < start", "off_by_one"))

problem("ridge-walk-supplies", "furthest-building-you-can-reach", top, "medium", "heights, pegs, ladders",
"Start at ridge platform 0 and visit the platforms in `heights` in order. A level or downward step is free. For a rise of d, spend either d pegs or one ladder. Each peg and ladder can be used once. Return the greatest zero-based index you can reach. If there are no platforms, return -1.",
[[[2, 7, 6, 9, 10], 3, 1], [[8, 8, 4], 0, 0]], ["Use the ladder for the rise of 5 and all three pegs for the rise of 3. Platform 3 is reachable.", ""],
lambda: [[a,r(0,15),r(0,4)] for a, in arrays(0,60,8000)] + [[[1,3,12],2,1]],
["At most 8000 platforms. Heights and pegs are integers from 0 to 10000. 0 <= ladders <= 8000."],
"O(n log(ladders+2))", "O(min(n,ladders+1))",
"Which rises save the most pegs when crossed by ladder?|Reserve ladders for the largest rises so far.|Put each rise into a min-heap. Once it holds too many rises, pay pegs for its smallest one.", """
reserved = []
for i in range(1,len(heights)):
    rise = heights[i]-heights[i-1]
    if rise>0:
        heapq.heappush(reserved,rise)
        if len(reserved)>ladders:
            pegs -= heapq.heappop(reserved)
        if pegs<0:
            return i-1
return len(heights)-1""", """
def fits(end):
    climbs = sorted(max(0,heights[i]-heights[i-1]) for i in range(1,end+1))
    return sum(climbs[:max(0,len(climbs)-ladders)]) <= pegs
lo,hi = -1,len(heights)
while hi-lo>1:
    mid = (hi+lo)//2
    if fits(mid):
        lo = mid
    else:
        hi = mid
return lo""", ("if pegs<0:", "if pegs<=0:", "off_by_one"))

problem("engraver-queue", "single-threaded-cpu", top, "medium", "jobs",
"One engraving machine takes jobs listed as [arrival time, run time]. A job's ID is its zero-based position in `jobs`. Whenever the machine is free, choose among all jobs that have arrived, including arrivals at that exact time. Choose the shortest run time, breaking ties by smaller ID. Run the job to completion. If nothing is ready, wait for the next arrival. Return the IDs in processing order, or [] for no jobs.",
[[[[3, 2], [1, 4], [5, 2], [4, 1]]], [[[7, 1]]]], ["Job 1 ends at 5. Job 3 is shortest, then job 0 wins the tie with job 2.", ""],
lambda: [[[[r(0,120),r(1,18)] for _ in range(n)]] for n in (0,1,2,3,4,5,9,16,60,7000)] + [[[[1,3],[4,1],[2,5]]]],
["At most 7000 jobs. Arrival times are integers from 0 to 10000 and run times from 1 to 10000."],
"O(n log n)", "O(n)", "What information decides the next job once arrivals are known?|Sweep arrivals and heap-order the waiting jobs.|When the machine is idle, advance the clock to the next arrival. Add every eligible job before selecting by duration and ID.", """
arrivals = sorted((a,d,i) for i,(a,d) in enumerate(jobs))
ready, order = [], []
clock = i = 0
while ready or i<len(arrivals):
    if not ready:
        clock = max(clock,arrivals[i][0])
    while i<len(arrivals) and arrivals[i][0]<=clock:
        arrival,duration,job = arrivals[i]
        heapq.heappush(ready,(duration,job))
        i += 1
    duration,job = heapq.heappop(ready)
    order.append(job)
    clock += duration
return order""", """
pending = set(range(len(jobs)))
order = []
clock = 0
while pending:
    clock = max(clock,min(jobs[i][0] for i in pending))
    i = min((i for i in pending if jobs[i][0]<=clock),key=lambda i:(jobs[i][1],i))
    order.append(i)
    pending.remove(i)
    clock += jobs[i][1]
return order""", ("(duration,job))", "(duration,-job))", "wrong_order"))

problem("shared-dial-window", "smallest-range-covering-elements-from-k-lists", merge, "hard", "channels",
"Each channel lists its available integer dial settings in nondecreasing order. Return an inclusive window [low, high] containing at least one setting from every channel. Minimize high - low, breaking ties by smaller low. Return [] if there are no channels or if any channel has no settings.",
[[[[2, 8], [4, 10], [3, 9]]], [[[1], []]]], ["[2, 4] and [8, 10] both span two units. Choose the earlier window.", ""],
lambda: [[[]],[[[]]],[[[-4]]],[[[3,3],[3],[3,3]]],[[[1,7],[7],[2,7]]]] + [
    [[sorted(r(-60,80) for _ in range(n)) for _ in range(k)]] for k,n in [(2,3),(4,2),(3,8),(5,12),(7,25),(32,300)]] ,
["At most 32 channels and 300 settings per channel. Integer settings are from -10000 to 10000."],
"O(N log(k+1)) for N settings and k channels", "O(k)",
"Which channel must advance to improve a window?|Merge one frontier value per channel.|Track the largest current setting and heap-order the smallest ones. After recording a window, advance a channel holding its low end.", """
if not channels or any(not row for row in channels):
    return []
heap = [(row[0],i,0) for i,row in enumerate(channels)]
heapq.heapify(heap)
high = max(row[0] for row in channels)
answer = [heap[0][0],high]
while True:
    low,i,j = heapq.heappop(heap)
    if high-low < answer[1]-answer[0]:
        answer = [low,high]
    if j+1 == len(channels[i]):
        return answer
    value = channels[i][j+1]
    high = max(high,value)
    heapq.heappush(heap,(value,i,j+1))""", """
items = sorted((v,i) for i,row in enumerate(channels) for v in row)
counts = Counter()
left = 0
best = (inf,0,0)
for high,i in items:
    counts[i] += 1
    while len(counts)==len(channels):
        low,j = items[left]
        best = min(best,(high-low,low,high))
        counts[j] -= 1
        if not counts[j]:
            del counts[j]
        left += 1
return list(best[1:]) if best[0]!=inf else []""", ("high-low < answer", "high-low <= answer", "wrong_order"))

problem("ferry-seat-check", "car-pooling", sweep, "medium", "groups, seats",
"A ferry runs once along stops numbered in increasing order. Each entry of `groups` is [passengers, board stop, leave stop]. A group rides together from its board stop up to but excluding its leave stop. At a shared stop, passengers leave before others board. Return True if the ferry can carry every group without exceeding `seats`, otherwise False. With no groups return True.",
[[[[3, 1, 5], [4, 5, 8]], 4], [[[2, 4, 8], [3, 2, 6]], 4]], ["The first three leave before four passengers board.", "Five seats are needed from stop 4 through the segment ending at stop 6."],
lambda: [[[[r(1,6),a,a+r(1,10)] for a in [r(0,70) for _ in range(n)]],r(0,30)] for n in (0,1,2,3,4,6,9,15,50,7500)] + [[[[1,2,3]],0]],
["At most 7500 groups. Each has 1 to 100 passengers. Integer stops satisfy 0 <= board < leave <= 10000. 0 <= seats <= 10000."],
"O(n log n)", "O(n)", "At which stops can the load change?|Sweep the net changes in passenger count.|Add each group at its start and subtract it at its end. Check the updated load after all changes at a stop.", """
changes = Counter()
for people,board,leave in groups:
    changes[board] += people
    changes[leave] -= people
load = 0
for stop in sorted(changes):
    load += changes[stop]
    if load>seats:
        return False
return True""", """
departures = []
free = seats
for start,end,num in sorted((a,b,p) for p,a,b in groups):
    while departures and departures[0][0]<=start:
        free += heapq.heappop(departures)[1]
    free -= num
    if free<0:
        return False
    heapq.heappush(departures,(end,num))
return True""", ("load>seats", "load>=seats", "off_by_one"))

problem("water-cart-stops", "minimum-number-of-refueling-stops", top, "hard", "distance, water, wells",
"A steam cart starts at position 0 with `water` units. Each unit carries it one distance unit forward. At a well [position, supply] the cart may stop once to take the full supply. Its tank has unlimited capacity. Wells are at distinct positions strictly between 0 and `distance`, listed in increasing order. Arriving with zero water is allowed. Return the fewest stops to reach `distance`, or -1 if it cannot be reached.",
[[15, 5, [[3, 3], [5, 7], [11, 4]]], [8, 2, [[3, 9]]]], ["Stop at 5 and 11 to reach 15. No single well suffices.", "The first well is out of reach."],
lambda: [[n*3+2,r(0,12),[[3*i+1,r(0,12)] for i in range(n)]] for n in (0,1,2,3,4,6,8,15,40,4500)] + [[0,0,[]],[6,6,[]],[8,4,[[4,4]]]],
["0 <= distance, water <= 100000. At most 4500 wells with integer positions and supplies from 0 to 100000."],
"O(n log n)", "O(n)", "If the cart falls short, which earlier well buys the most reach?|Keep reachable well supplies in a max-heap.|When more water is needed, count a stop at the largest unused supply already passed. Release all newly reachable wells before choosing again.", """
reach = water
available = []
i = stops = 0
while reach < distance:
    while i<len(wells) and wells[i][0]<=reach:
        heapq.heappush(available,-wells[i][1])
        i += 1
    if not available:
        return -1
    reach -= heapq.heappop(available)
    stops += 1
return stops""", """
reach = [water]+[-1]*len(wells)
for i,(position,supply) in enumerate(wells):
    for k in range(i,-1,-1):
        if reach[k]>=position:
            reach[k+1] = max(reach[k+1],reach[k]+supply)
return next((i for i,v in enumerate(reach) if v>=distance),-1)""", ("wells[i][0]<=reach", "wells[i][0]<reach", "off_by_one"))

problem("packing-crew-score", "maximum-performance-of-a-team", top, "hard", "crew, limit",
"Each available packer in `crew` has [speed, accuracy]. Choose at most `limit` packers. A nonempty team's score is the sum of its speeds multiplied by its lowest accuracy. Return the greatest score as an exact integer. Choosing nobody scores 0.",
[[[[7, 2], [4, 6], [5, 5]], 2], [[[8, 9]], 0]], ["The last two packers score (4 + 5) × 5 = 45.", ""],
lambda: [[[[r(1,60),r(1,90)] for _ in range(n)],r(0,n+1)] for n in (0,1,2,3,4,5,9,16,40,6500)] + [[[[100000,100000],[100000,100000]],2]],
["At most 6500 packers. Speeds and accuracies are integers from 1 to 100000. 0 <= limit <= 6501."],
"O(n log n)", "O(n)", "If accuracy must meet a threshold, which speeds should you keep?|Sweep accuracy from high to low with a heap of speeds.|Keep the fastest allowed team among the packers seen so far. Score its total speed at each new accuracy threshold.", """
fastest = []
total = best = 0
for speed,accuracy in sorted(crew,key=lambda p:-p[1]):
    heapq.heappush(fastest,speed)
    total += speed
    if len(fastest)>limit:
        total -= heapq.heappop(fastest)
    best = max(best,total*accuracy)
return best""", """
best = 0
for threshold in {a for s,a in crew}:
    speeds = sorted((s for s,a in crew if a>=threshold),reverse=True)
    best = max(best,threshold*sum(speeds[:limit]))
return best""", ("return best", "return best % 1000000007", "wrong_return"))

