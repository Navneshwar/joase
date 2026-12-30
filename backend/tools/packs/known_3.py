import random
r = random.randint
P = []


def E(**k):
    P.append(k)


def one(values):
    return [[value] for value in values]


def numbers(n, low, high):
    return [r(low, high) for _ in range(n)]


E(id="mobile-tag-tour", title="Mobile Tag Tour", topic="trees", method="tree-depth-first",
  level="easy", leetcode="binary-tree-preorder-traversal",
  statement="A hanging mobile has a numbered tag at each joint. Starting at `root`, record the current tag, then visit its entire left branch, then its entire right branch by the same rule. Return the recorded numbers, including repeats. An empty mobile gives an empty list.",
  solution='''
def mobile_tag_tour(root):
    tags = []
    pending = [root] if root else []
    while pending:
        joint = pending.pop()
        tags.append(joint.val)
        # Push the right branch first so the left one comes off first.
        if joint.right:
            pending.append(joint.right)
        if joint.left:
            pending.append(joint.left)
    return tags''', second='''
def mobile_tag_tour(root):
    if root is None:
        return []
    return [root.val] + mobile_tag_tour(root.left) + mobile_tag_tour(root.right)''',
  wrong=[(("pending.append(joint.right)", "pending.append(joint.left) if joint.left else None"), "wrong_structure")],
  hints=["Which tag do you write before following a branch?","Keep the waiting branches on a stack.","Take one joint off and record its tag. Put its children on in reverse visit order."],
  shown=[[[8,5,2,None,7]],[[4,None,-6]]], whys=["The left branch contributes 5 and 7 before the right tag 2.","The only branch leads from 4 to -6."],
  more=lambda: one([[], [0], [-100], [7, 7], [2, 1, None, 0], [3, None, 2, 1]] + [numbers(n, -100, 100) for n in (5, 9, 17, 31, 100)]),
  limits=["0 to 100 joints","-100 <= tag <= 100"], time="O(n)", space="O(h) plus the output", kinds=["tree"])


E(id="pottery-price-podium", title="Pottery Price Podium", topic="arrays", method="one-pass",
  level="easy", leetcode="third-maximum-number",
  statement="A pottery stall lists integer prices in `prices`. Return the third highest distinct price. If the nonempty list contains fewer than three distinct prices, return its highest price.",
  solution='''
def pottery_price_podium(prices):
    leaders = []
    for price in prices:
        if price not in leaders:
            leaders.append(price)
            leaders.sort(reverse=True)
            if len(leaders) > 3:
                leaders.pop()
    return leaders[2] if len(leaders) == 3 else leaders[0]''', second='''
def pottery_price_podium(prices):
    ranked = sorted(set(prices), reverse=True)
    return ranked[2] if len(ranked) >= 3 else ranked[0]''',
  wrong=[(("if price not in leaders:", "if True:"), "wrong_duplicates")],
  hints=["Can two equal prices take two places?","Keep only the three highest distinct prices seen so far.","Insert each new candidate in rank order. Drop fourth place as soon as it appears."],
  shown=[[[12,8,12,4,9]],[[6,11,6]]], whys=["The three highest prices are 12, 9 and 8.","Only two prices appear, so return 11."],
  more=lambda: one([[0], [-7, -7], [1, 0], [9, 9, 9, 9], [-2, -5, -9], [2147483647, 0, -2147483648]] + [numbers(n, -25, 25) for n in (4, 8, 15, 36, 90)]),
  limits=["1 <= len(prices) <= 10000","Prices are signed 32-bit integers."], time="O(n)", space="O(1)")


E(id="kiln-lamp-log", title="Kiln Lamp Log", topic="arrays", method="prefix-sum",
  level="medium", leetcode="binary-subarrays-with-sum",
  statement="In `log`, a 1 marks a minute with the kiln lamp on and a 0 marks a minute with it off. Return the number of nonempty contiguous stretches containing exactly `goal` lit minutes. Different endpoints count separately. Return 0 if none qualify.",
  solution='''
def kiln_lamp_log(log, goal):
    counts = {0: 1}
    lit = total = 0
    for minute in log:
        lit += minute
        # Each matching earlier prefix supplies one starting point.
        total += counts.get(lit - goal, 0)
        counts[lit] = counts.get(lit, 0) + 1
    return total''', second='''
def kiln_lamp_log(log, goal):
    total = 0
    for start in range(len(log)):
        lit = 0
        for end in range(start, len(log)):
            lit += log[end]
            if lit > goal:
                break
            total += lit == goal
    return total''',
  wrong=[(("counts = {0: 1}", "counts = {}"), "wrong_start")],
  hints=["How do the totals before and after a stretch differ?","Count frequencies of earlier prefix sums.","For each end, look up the current sum minus the goal. Add that frequency before recording the new sum."],
  shown=[[[0,1,1,0],2],[[1,0,0,1,0],0]], whys=["A stretch covering both middle minutes has two choices at each end.","The two-minute dark run gives three stretches and the final dark minute gives one."],
  more=lambda: [[[0], 0], [[1], 0], [[1], 1], [[0], 1], [[1, 1, 1], 3], [[0, 0, 0], 2]] + [[numbers(n, 0, 1), n // 3] for n in (5, 11, 24, 53)] + [[[0] * 24000, 0]],
  limits=["1 <= len(log) <= 30000","0 <= goal <= len(log)"], time="O(n)", space="O(n)")


E(id="swap-fare-digits", title="Swap Fare Digits", topic="greedy", method="sort-then-pick",
  level="medium", leetcode="maximum-swap",
  statement="A fare board shows the nonnegative integer `fare` in decimal with no leading zeros. You may exchange two digit positions once or leave them alone. Return the largest integer the board can show.",
  solution='''
def swap_fare_digits(fare):
    digits = list(str(fare))
    last = {digit: i for i, digit in enumerate(digits)}
    for i, digit in enumerate(digits):
        # Improve the earliest possible place using the rightmost best digit.
        for value in range(9, int(digit), -1):
            j = last.get(str(value), -1)
            if j > i:
                digits[i], digits[j] = digits[j], digits[i]
                return int("".join(digits))
    return fare''', second='''
def swap_fare_digits(fare):
    digits = list(str(fare))
    best = fare
    for i in range(len(digits)):
        for j in range(i + 1, len(digits)):
            digits[i], digits[j] = digits[j], digits[i]
            best = max(best, int("".join(digits)))
            digits[i], digits[j] = digits[j], digits[i]
    return best''',
  wrong=[(("j = last.get(str(value), -1)", "j = digits.index(str(value)) if str(value) in digits else -1"), "misread")],
  hints=["Which place matters most when two fares differ?","Improve the first digit with a larger digit to its right.","Try larger digits from highest to lowest. For equal candidates, moving the rightmost one delays the smaller replacement."],
  shown=[[4818],[7610]], whys=["Swapping 4 with the last 8 gives 8814.","The digits already run from largest to smallest."],
  more=lambda: one([0, 7, 11, 18, 81, 100000000, 10009, 6226, 91998, 12345678, 70000007, 630421]),
  limits=["0 <= fare <= 100000000"], time="O(d) for d digits", space="O(d)")


E(id="join-quilt-patches", title="Join Quilt Patches", topic="graphs", method="flood-fill",
  level="hard", leetcode="making-a-large-island",
  statement="On a square `quilt`, a 1 is a stitched square and a 0 is bare. Squares sharing a side belong to the same patch if both are stitched, directly or through other stitched squares. Stitch at most one bare square. Return the largest patch size you can obtain. A fully stitched quilt counts as one patch.",
  solution='''
def join_quilt_patches(quilt):
    n = len(quilt)
    labels = [[0] * n for _ in quilt]
    sizes = [0]
    
    def neighbours(row, col):
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            a, b = row + dr, col + dc
            if 0 <= a < n and 0 <= b < n:
                yield a, b
    
    for row in range(n):
        for col in range(n):
            if not quilt[row][col] or labels[row][col]:
                continue
            label = len(sizes)
            pending = [(row, col)]
            labels[row][col] = label
            size = 0
            while pending:
                a, b = pending.pop()
                size += 1
                for x, y in neighbours(a, b):
                    if quilt[x][y] and not labels[x][y]:
                        labels[x][y] = label
                        pending.append((x, y))
            sizes.append(size)
    
    best = max(sizes)
    for row in range(n):
        for col in range(n):
            if not quilt[row][col]:
                # Several sides may touch the same patch.
                touching = {labels[a][b] for a, b in neighbours(row, col)}
                best = max(best, 1 + sum(sizes[tag] for tag in touching))
    return best''', second='''
def join_quilt_patches(quilt):
    n = len(quilt)
    best = 0
    for row in range(n):
        for col in range(n):
            if quilt[row][col]:
                continue
            seen = {(row, col)}
            stack = [(row, col)]
            while stack:
                x, y = stack.pop()
                for a, b in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                    if 0 <= a < n and 0 <= b < n and quilt[a][b] and (a, b) not in seen:
                        seen.add((a, b))
                        stack.append((a, b))
            best = max(best, len(seen))
    return best or n * n''',
  wrong=[(("{labels[a][b] for a, b in neighbours(row, col)}", "[labels[a][b] for a, b in neighbours(row, col)]"), "wrong_duplicates")],
  hints=["Can one stitch touch the same patch twice?","Give each connected patch a label and record its size.","For each bare square collect the distinct neighbouring labels. Add their sizes and one for the new stitch."],
  shown=[[[[1,0,1],[1,0,1],[0,0,1]]],[[[0,0,0],[0,1,0],[0,0,0]]]], whys=["A stitch in the middle column can join patches of sizes two and three.","One new stitch beside the center makes a pair."],
  more=lambda: one([[[0]], [[1]], [[0, 0], [0, 0]], [[1, 1, 1]] * 3, [[1, 1, 1], [1, 0, 1], [1, 1, 1]]] + [[numbers(n, 0, 1) for _ in range(n)] for n in (3, 4, 5, 6, 8)] + [[[int(i % 2 == 0 or j == 0) for j in range(130)] for i in range(130)]]),
  limits=["1 <= side length <= 500","Every entry is 0 or 1."], time="O(n²)", space="O(n²)")


E(id="nursery-tag-favourites", title="Nursery Tag Favourites", topic="trees", method="search-tree-order",
  level="easy", leetcode="find-mode-in-binary-search-tree",
  statement="A nursery files tag numbers in a nonempty binary search tree `root`. At each node all numbers in the left subtree are at most its number and all numbers in the right are at least its number. Return each number occurring with the highest frequency once, in any order.",
  solution='''
def nursery_tag_favourites(root):
    stack = []
    node = root
    previous = None
    run = best = 0
    modes = []
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        # In sorted order, equal tags form one uninterrupted run.
        run = run + 1 if node.val == previous else 1
        if run > best:
            best = run
            modes = [node.val]
        elif run == best:
            modes.append(node.val)
        previous = node.val
        node = node.right
    return modes''', second='''
def nursery_tag_favourites(root):
    counts = {}
    pending = [root]
    while pending:
        node = pending.pop()
        counts[node.val] = counts.get(node.val, 0) + 1
        if node.left:
            pending.append(node.left)
        if node.right:
            pending.append(node.right)
    peak = max(counts.values())
    return [tag for tag in counts if counts[tag] == peak]''',
  wrong=[(("modes = [node.val]", "modes.append(node.val)"), "wrong_return")],
  hints=["Which walk puts equal tags side by side?","Measure runs during an inorder walk.","Reset the winners when a run breaks the record. Add a winner when a run ties it."],
  shown=[[[7,5,9,5,None,9,10]],[[4,4,8]]], whys=["Both 5 and 9 occur twice.","Tag 4 appears at two joints."],
  more=lambda: one([[1], [-100000], [100000, 0], [2, 2, 2], [5, 3, 8], [6, 5, 7, 5], [8, None, 8, None, 8], [-5, -6, -5], [1, 0, 1, 0], [9, 8, 9, 8, 8], [4, 2, 6, 1, 3, 5, 7]]),
  limits=["1 to 10000 nodes","-100000 <= tag <= 100000"], time="O(n)", space="O(h) plus the output", kinds=["tree"], compare="return_unordered")


E(id="layered-receipt-stamps", title="Layered Receipt Stamps", topic="greedy", method="sort-then-pick",
  level="medium", leetcode="partitioning-into-minimum-number-of-deci-binary-numbers",
  statement="A receipt total `total` is a positive decimal string without leading zeros. Each stamp adds a positive base-ten number whose digits are all 0 or 1. Stamp values may repeat and may have different lengths. Return the fewest stamps whose ordinary sum equals the total.",
  solution='''
def layered_receipt_stamps(total):
    # A stamp supplies at most one unit in each column.
    return int(max(total))''', second='''
def layered_receipt_stamps(total):
    columns = [int(digit) for digit in total]
    stamps = 0
    while any(columns):
        columns = [max(0, digit - 1) for digit in columns]
        stamps += 1
    return stamps''',
  wrong=[(("int(max(total))", "max(total.count(digit) for digit in set(total))"), "misread")],
  hints=["How much can one stamp contribute to a digit column?","Look for the column that needs the most layers.","Use one layer across every column still needing a unit. The largest digit gives both a lower bound and enough layers."],
  shown=[["407"],["11010"]], whys=["The ones column needs seven layers, and four of those can also supply hundreds.","The entire value fits on one stamp."],
  more=lambda: one(['1', '9', '20', '100000', '999', '90909', '222222', '54321', '105030', '44440044', '81234567890']),
  limits=["1 <= len(total) <= 100000","Digits 0 through 9 only, first digit nonzero."], time="O(n)", space="O(1)")


E(id="print-mobile-pattern", title="Print Mobile Pattern", topic="trees", method="tree-depth-first",
  level="medium", leetcode="construct-string-from-binary-tree",
  statement="Encode a nonempty hanging mobile `root` as one string. Write each joint's integer label in decimal, followed by its left and right branch encodings in that order, each inside parentheses. Omit an absent right branch. For an absent left branch write () only if the right branch exists. Use no spaces.",
  solution='''
def print_mobile_pattern(root):
    parts = []
    pending = [root]
    while pending:
        item = pending.pop()
        if isinstance(item, str):
            parts.append(item)
            continue
        parts.append(str(item.val))
        # Queue punctuation along with nodes, in reverse printing order.
        if item.right:
            pending.extend([")", item.right, "("])
        if item.left:
            pending.extend([")", item.left, "("])
        elif item.right:
            parts.append("()")
    return "".join(parts)''', second='''
def print_mobile_pattern(root):
    def encode(node):
        if not node:
            return ""
        left = encode(node.left)
        right = encode(node.right)
        text = str(node.val)
        if left or right:
            text += "(" + left + ")"
        if right:
            text += "(" + right + ")"
        return text
    return encode(root)''',
  wrong=[(("parts.append(\"()\")", "parts.append(\"\")"), "misread")],
  hints=["How would a reader tell an only-left child from an only-right child?","Print the parent before either branch.","Reserve an empty pair for a missing left child when a right child follows. Leaves need just their labels."],
  shown=[[[12,None,-5,8]],[[7,0,-3]]], whys=["The missing left branch at 12 gives 12()(-5(8)).","Both branches are leaves, giving 7(0)(-3)."],
  more=lambda: one([[0], [-1000], [1000], [1, 1], [3, None, 3], [6, 5, None, 4], [5, 2, 7, None, 3]] + [numbers(n, -1000, 1000) for n in (6, 13, 23, 51)]),
  limits=["1 to 10000 joints","-1000 <= label <= 1000"], time="O(n)", space="O(n)", kinds=["tree"])


E(id="nearby-meter-readings", title="Nearby Meter Readings", topic="hashing", method="hash-lookup",
  level="hard", leetcode="contains-duplicate-iii",
  statement="A meter logs integer `readings` in time order. Return True if two distinct indices differ by at most `steps` and their readings differ in absolute value by at most `tolerance`. Return False if no pair meets both limits.",
  solution='''
def nearby_meter_readings(readings, steps, tolerance):
    width = tolerance + 1
    buckets = {}
    for i, value in enumerate(readings):
        bucket = value // width
        # More distant buckets cannot hold a close enough reading.
        for near in (bucket - 1, bucket, bucket + 1):
            if near in buckets and abs(value - buckets[near]) <= tolerance:
                return True
        buckets[bucket] = value
        if i >= steps:
            del buckets[readings[i - steps] // width]
    return False''', second='''
def nearby_meter_readings(readings, steps, tolerance):
    for i, value in enumerate(readings):
        for j in range(max(0, i - steps), i):
            if abs(value - readings[j]) <= tolerance:
                return True
    return False''',
  wrong=[(("<= tolerance:", "< tolerance:"), "off_by_one")],
  hints=["Which earlier minutes are still close enough?","Group the active readings in buckets of width one more than the tolerance.","Check the current bucket and its two neighbours. Expire the oldest reading after checking the last index it can pair with."],
  shown=[[[-7,14,-4],2,3],[[8,21,9],1,1]], whys=["The first and last readings are two steps and three units apart.","The close readings 8 and 9 are two steps apart."],
  more=lambda: [[[0, 0], 1, 0], [[0, 1], 1, 0], [[1, 9, 1], 1, 0], [[-4, -1], 1, 2], [[0, -1], 1, 1], [[-1000000000, 1000000000], 1, 1000000000]] + [[numbers(n, -60, 60), n // 2, n % 4] for n in (6, 12, 25, 45)] + [[list(range(16000)), 15999, 0]],
  limits=["2 <= len(readings) <= 100000","1 <= steps < len(readings)","-10^9 <= reading <= 10^9; 0 <= tolerance <= 10^9"], time="O(n) expected", space="O(steps)")


E(id="cord-spacer-links", title="Cord Spacer Links", topic="linked-list", method="rewire-links",
  level="medium", leetcode="insert-greatest-common-divisors-in-linked-list",
  statement="Each link in a nonempty cord `head` carries a positive integer. Between every two originally consecutive links insert one new link labelled with the largest positive integer that divides both labels evenly. Return the head of the resulting cord. A single link stays as it is.",
  solution='''
def cord_spacer_links(head):
    left = head
    while left.next:
        right = left.next
        spacer = ListNode(gcd(left.val, right.val))
        left.next = spacer
        spacer.next = right
        # Resume at the next original link.
        left = right
    return head''', second='''
def cord_spacer_links(head):
    labels = []
    node = head
    while node:
        if labels:
            a, b = labels[-1], node.val
            divisor = min(a, b)
            while a % divisor or b % divisor:
                divisor -= 1
            labels.append(divisor)
        labels.append(node.val)
        node = node.next
    result = None
    for label in reversed(labels):
        node = ListNode(label)
        node.next = result
        result = node
    return result''',
  wrong=[(("gcd(left.val, right.val)", "min(left.val, right.val)"), "misread")],
  hints=["Which two labels determine each spacer?","Keep references to both original neighbours.","Find their greatest common divisor and link it between them. Continue from the original right neighbour."],
  shown=[[[24,36,15]],[[13,26]]], whys=["The new labels are 12 between 24 and 36, and 3 between 36 and 15.","13 divides both labels, so insert 13."],
  more=lambda: one([[1], [1000], [7, 7], [1, 14], [9, 10], [81, 27, 9], [8, 15, 8]] + [numbers(n, 1, 1000) for n in (5, 11, 19, 40)]),
  limits=["1 to 5000 original links","1 <= label <= 1000"], time="O(n log M) for maximum label M", space="O(1) besides new links", kinds=["list"], nodes_out=True)


E(id="three-glaze-samples", title="Three Glaze Samples", topic="others", method="simulation",
  level="easy", leetcode="count-good-triplets",
  statement="A potter set out glaze samples with integer shades `shades`. Count triples of positions i < j < k for which the absolute shade differences of (i,j), (j,k) and (i,k) are at most `a`, `b` and `c`, respectively. Equal shades at different positions count separately. Return 0 if none qualify.",
  solution='''
def three_glaze_samples(shades, a, b, c):
    count = 0
    for j, middle in enumerate(shades):
        for i in range(j):
            if abs(shades[i] - middle) > a:
                continue
            for k in range(j + 1, len(shades)):
                if abs(middle - shades[k]) <= b and abs(shades[i] - shades[k]) <= c:
                    count += 1
    return count''', second='''
def three_glaze_samples(shades, a, b, c):
    # For each middle position, prefix counts answer how many left values fit.
    total = 0
    for j in range(1, len(shades) - 1):
        prefix = [0] * 1002
        for left in shades[:j]:
            prefix[left + 1] += 1
        for value in range(1001):
            prefix[value + 1] += prefix[value]
        for right in shades[j + 1:]:
            if abs(shades[j] - right) <= b:
                low = max(0, shades[j] - a, right - c)
                high = min(1000, shades[j] + a, right + c)
                if low <= high:
                    total += prefix[high + 1] - prefix[low]
    return total''',
  wrong=[(("abs(shades[i] - shades[k]) <= c", "abs(shades[i] - shades[k]) < c"), "off_by_one")],
  hints=["Does swapping two samples preserve their roles?","Choose a middle position, then one position on either side.","Reject left samples that miss the first limit. For every remaining pair check the two differences involving the right sample."],
  shown=[[[8,11,9,15],3,2,1],[[7,7,7,7],0,0,0]], whys=["Only 8, 11, 9 meets all three limits.","Every choice of three positions works, giving four triples."],
  more=lambda: [[[0, 0, 0], 0, 0, 0], [[1, 2, 3], 1, 1, 1], [[1000, 0, 1000], 1000, 1000, 0], [[5, 3, 1], 2, 2, 4]] + [[numbers(n, 0, 20), n, n // 2, n % 7] for n in (4, 6, 9, 15, 24, 32, 47)],
  limits=["3 <= len(shades) <= 100","All shades and limits are integers from 0 to 1000."], time="O(n³)", space="O(1)")


E(id="awl-stitch-code", title="Awl Stitch Code", topic="backtracking", method="arrangements",
  level="medium", leetcode="the-k-th-lexicographical-string-of-all-happy-strings-of-length-n",
  statement="A stitch card has `n` marks. Each mark is a, b or c, and consecutive marks must differ. Sort all valid cards alphabetically with a before b before c. Return the card at position `k`, counting from 1, or the empty string if that position is missing.",
  solution='''
def awl_stitch_code(n, k):
    card = []
    for position in range(n):
        # Each allowed mark starts an equally sized block of completions.
        block = 2 ** (n - position - 1)
        for mark in "abc":
            if card and mark == card[-1]:
                continue
            if k <= block:
                card.append(mark)
                break
            k -= block
        else:
            return ""
    return "".join(card)''', second='''
def awl_stitch_code(n, k):
    def cards(prefix):
        if len(prefix) == n:
            yield prefix
        else:
            for mark in "abc":
                if not prefix.endswith(mark):
                    yield from cards(prefix + mark)
    for rank, card in enumerate(cards(""), 1):
        if rank == k:
            return card
    return ""''',
  wrong=[(("k <= block", "k < block"), "off_by_one")],
  hints=["How many cards start with each possible first mark?","Count the completions under each prefix.","Every later position has two choices. Subtract whole blocks until the requested rank falls inside one, then choose its next mark."],
  shown=[[3,4],[2,8]], whys=["The first four cards are aba, abc, aca and acb.","Only six two-mark cards exist."],
  more=lambda: [[1, 1], [1, 3], [1, 4], [2, 2], [2, 6], [3, 12], [3, 13], [4, 20], [5, 48], [6, 95], [10, 100]],
  limits=["1 <= n <= 10","1 <= k <= 100"], time="O(n)", space="O(n)")


E(id="directory-visit-ledger", title="Directory Visit Ledger", topic="hashing", method="counting",
  level="medium", leetcode="subdomain-visit-count",
  statement="A directory logs `entries` as strings containing a positive count, one space and a full domain name. Each visit counts once for the full name and for every suffix obtained by dropping whole labels from the left. Add counts across all entries. Return one string per distinct name in the same count-space-name format, in any order.",
  solution='''
def directory_visit_ledger(entries):
    totals = {}
    for entry in entries:
        count, name = entry.split()
        while True:
            totals[name] = totals.get(name, 0) + int(count)
            if "." not in name:
                break
            name = name.split(".", 1)[1]
    return [f"{count} {name}" for name, count in totals.items()]''', second='''
def directory_visit_ledger(entries):
    records = []
    names = set()
    for entry in entries:
        count, domain = entry.split()
        records.append((int(count), domain))
        labels = domain.split(".")
        for i in range(len(labels)):
            names.add(".".join(labels[i:]))
    result = []
    for name in names:
        total = sum(count for count, domain in records
                    if domain == name or domain.endswith("." + name))
        result.append(f"{total} {name}")
    return result''',
  wrong=[(("totals.get(name, 0) + int(count)", "int(count)"), "wrong_duplicates")],
  hints=["What does a visit to a three-label name add to its last two labels?","Accumulate counts in a dictionary keyed by suffix.","Credit the full name first. Drop the leftmost label and repeat until the final label has received its count."],
  shown=[[["6 ink.kit.art","3 kit.art"]],[["4 pen.map","7 pencil.map","2 pen.ink"]]], whys=["kit.art and art each get nine visits, and ink.kit.art gets six.","map receives eleven visits and ink receives two."],
  more=lambda: one([['1 a.b'], ['10000 z.q'], ['2 a.b.c'], ['1 a.b', '1 a.b'], ['5 in.art', '3 pin.art'], ['2 x.y.z', '9 y.z'], ['4 f.g', '2 g.f']] + [[f'{i + 1} shelf.{chr(97 + i % 4)}.shop' for i in range(n)] for n in (4, 8, 16, 40)]),
  limits=["1 <= len(entries) <= 100","1 <= count <= 10000; each entry has at most 100 characters.","Names have two or three nonempty lowercase English-letter labels separated by dots."], time="O(L) for total input length L", space="O(L)", compare="return_unordered")


E(id="next-seed-weight", title="Next Seed Weight", topic="trees", method="tree-depth-first",
  level="easy", leetcode="second-minimum-node-in-a-binary-tree",
  statement="In a nonempty tree of seed trays `root`, each tray has zero or two children. Each label is a positive weight. An internal tray carries the smaller of its children's weights. Return the second smallest distinct weight anywhere in the tree, or -1 if there is only one distinct weight.",
  solution='''
def next_seed_weight(root):
    lightest = root.val
    next_weight = None
    pending = [root]
    while pending:
        node = pending.pop()
        if node.val > lightest:
            # Descendants cannot improve on this branch's minimum.
            if next_weight is None or node.val < next_weight:
                next_weight = node.val
        elif node.left:
            pending.extend([node.left, node.right])
    return -1 if next_weight is None else next_weight''', second='''
def next_seed_weight(root):
    weights = set()
    def visit(node):
        if node:
            weights.add(node.val)
            visit(node.left)
            visit(node.right)
    visit(root)
    ordered = sorted(weights)
    return ordered[1] if len(ordered) > 1 else -1''',
  wrong=[(("node.val < next_weight", "node.val > next_weight"), "misread")],
  hints=["Where does the lightest weight appear?","Search the branches that still carry the minimum.","When a label exceeds the root, keep it as a candidate. The labels below it can only match or exceed it."],
  shown=[[[3,3,11,9,3]],[[12,12,12]]], whys=["The distinct weights are 3, 9 and 11.","All trays carry 12."],
  more=lambda: one([[1], [2147483647], [1, 1, 2], [5, 6, 5], [2, 2, 2, 3, 2, 4, 2], [7, 7, 7, 7, 7, 7, 7], [1, 2147483647, 1]] + [[v, v, v + 4, v + 1, v, v + 4, v + 9] for v in (4, 10, 22, 99)]),
  limits=["1 to 25 nodes","1 <= weight <= 2147483647"], time="O(n)", space="O(h)", kinds=["tree"])


E(id="sort-tray-sections", title="Sort Tray Sections", topic="arrays", method="one-pass",
  level="medium", leetcode="max-chunks-to-make-sorted",
  statement="A tray holds `tiles`, a permutation of the integers from 0 through len(tiles)-1. Cut the row into nonempty contiguous sections covering every tile. Sort each section in ascending order, then join the sections in their original order. Return the largest number of sections that can produce a fully sorted row.",
  solution='''
def sort_tray_sections(tiles):
    largest = -1
    sections = 0
    for end, tile in enumerate(tiles):
        largest = max(largest, tile)
        # This prefix contains exactly the values from 0 through end.
        if largest == end:
            sections += 1
    return sections''', second='''
def sort_tray_sections(tiles):
    n = len(tiles)
    best = 1
    for cuts in range(1 << (n - 1)):
        joined = []
        start = 0
        count = 0
        for end in range(n):
            if end == n - 1 or cuts & (1 << end):
                joined.extend(sorted(tiles[start:end + 1]))
                count += 1
                start = end + 1
        if joined == list(range(n)):
            best = max(best, count)
    return best''',
  wrong=[(("if largest == end:", "if tile == end:"), "misread")],
  hints=["When can the first few tiles stay entirely within their prefix?","Track the largest tile seen.","A prefix ending at index i holds i+1 different numbers. If its maximum is i, every one belongs there and a cut is safe."],
  shown=[[[2,0,1,4,3,5]],[[1,3,0,2]]], whys=["The sections [2,0,1], [4,3] and [5] can each be sorted independently.","Every proper prefix contains a tile that belongs farther right."],
  more=lambda: one([[0], [0, 1], [1, 0], [0, 2, 1], [2, 1, 0], [1, 0, 3, 2], list(range(10)), list(reversed(range(10)))] + [random.sample(range(n), n) for n in (5, 7, 8, 9)]),
  limits=["1 <= len(tiles) <= 10"], time="O(n)", space="O(1)")


E(id="exact-dye-range", title="Exact Dye Range", topic="arrays", method="one-pass",
  level="hard", leetcode="count-subarrays-with-fixed-bounds",
  statement="A dye strip has positive readings `dyes`. Count its nonempty contiguous sections whose minimum is exactly `low` and whose maximum is exactly `high`. Count by endpoint positions, even when two sections read alike. Return 0 if no section qualifies, including when low exceeds high.",
  solution='''
def exact_dye_range(dyes, low, high):
    outside = last_low = last_high = -1
    total = 0
    for end, dye in enumerate(dyes):
        if dye < low or dye > high:
            outside = end
        if dye == low:
            last_low = end
        if dye == high:
            last_high = end
        # Start after the last outsider and include both latest endpoints.
        total += max(0, min(last_low, last_high) - outside)
    return total''', second='''
def exact_dye_range(dyes, low, high):
    total = 0
    for start in range(len(dyes)):
        smallest = largest = dyes[start]
        for end in range(start, len(dyes)):
            smallest = min(smallest, dyes[end])
            largest = max(largest, dyes[end])
            if smallest < low or largest > high:
                break
            if smallest == low and largest == high:
                total += 1
    return total''',
  wrong=[(("min(last_low, last_high)", "max(last_low, last_high)"), "misread")],
  hints=["For a fixed end, which starts include both required readings?","Remember the latest low, high and out-of-range positions.","Start after the last out-of-range position. The earlier of the latest low and high gives the last possible start."],
  shown=[[[4,6,4,8,6],4,6],[[7,7,3,7],7,7]], whys=["Three sections in the first three readings contain both 4 and 6.","The first pair supplies three sections, and the final 7 supplies one."],
  more=lambda: [[[1, 1], 1, 1], [[2, 3], 3, 2], [[1, 1000000], 1, 1000000], [[4, 5, 4], 4, 6], [[2, 9, 5], 2, 5], [[8, 6, 4, 6], 4, 8]] + [[numbers(n, 1, 8), 2, 7] for n in (5, 12, 31, 75)] + [[[3, 5] * 12000, 3, 5]],
  limits=["2 <= len(dyes) <= 100000","Readings and both bounds are integers from 1 to 1000000."], time="O(n)", space="O(1)")


E(id="lamp-mask-requests", title="Lamp Mask Requests", topic="arrays", method="prefix-sum",
  level="medium", leetcode="xor-queries-of-a-subarray",
  statement="Each item in `masks` tells which lamps a switch toggles, with one bit per lamp. For each pair [left, right] in `requests`, start with all lamps off and apply every switch from zero-based index left through right inclusive. Return the resulting integer masks in request order. Requests act independently, including repeats.",
  solution='''
def lamp_mask_requests(masks, requests):
    prefix = [0]
    for mask in masks:
        prefix.append(prefix[-1] ^ mask)
    # Toggling the earlier prefix again cancels it out.
    return [prefix[right + 1] ^ prefix[left] for left, right in requests]''', second='''
def lamp_mask_requests(masks, requests):
    answers = []
    for left, right in requests:
        result = 0
        for i in range(left, right + 1):
            result ^= masks[i]
        answers.append(result)
    return answers''',
  wrong=[(("prefix[right + 1]", "prefix[right]"), "off_by_one")],
  hints=["What happens when the same switch fires twice?","Save cumulative XOR values at the boundaries.","Take the prefix ending after the right index. XOR it with the prefix before the left index to cancel earlier switches."],
  shown=[[[6,12,5],[[1,2],[0,0],[0,2]]],[[9,9,17],[[0,1],[2,2],[0,1]]]], whys=["12 XOR 5 gives 9, the single switch gives 6, and all three give 15.","The two 9 masks cancel each time, while the single 17 stays on."],
  more=lambda: [[[1], [[0, 0]]], [[1000000000], [[0, 0]]], [[3, 4], [[1, 1], [0, 1]]], [[7, 7, 7, 7], [[0, 3], [1, 3]]]] + [[numbers(n, 1, 1000), [[i, n - 1 - i] for i in range((n + 1) // 2)]] for n in (3, 6, 10, 17, 31, 55)] + [[[1] * 15000, [[i, 14999] for i in range(3200)]]],
  limits=["1 <= len(masks), len(requests) <= 30000","1 <= mask <= 10^9","0 <= left <= right < len(masks)"], time="O(n + q)", space="O(n) plus the output")
