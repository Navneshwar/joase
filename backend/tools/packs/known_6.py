import random

r = random.randint
P = []


def E(**k):
    P.append(k)


E(id="stamp-ink-count", title="Ink at the Stamp Table", topic="hashing", method="hash-lookup", level="easy", leetcode="jewels-and-stones",
  statement="At a stamp table, each letter in `wanted` names a different ink. Each letter in `strip` records one stamp. Count the stamps made with a wanted ink. Uppercase and lowercase letters name different inks. Return zero if none match.",
  solution='''
def stamp_ink_count(wanted, strip):
    inks = set(wanted)
    return sum(ink in inks for ink in strip)''', second='''
def stamp_ink_count(wanted, strip):
    return sum(strip.count(ink) for ink in wanted)''',
  wrong=[(("for ink in strip", "for ink in set(strip)"), "wrong_duplicates")],
  hints=["Can the same ink earn several counts?", "Use a set of wanted inks.", "Visit every stamp on the strip. Add one each time its ink belongs to the set."],
  shown=[["Qb","bBBQb"],["u","UU"]], whys=["Two b stamps and one Q stamp qualify.", "The cases differ."],
  more=lambda: [["k","k"],["aA","AaAa"],["pq","zzzzz"]] + [["Fgh","".join(random.choices("fFghH", k=n))] for n in (3,5,7,9,14,31,50)],
  limits=["1 <= len(wanted), len(strip) <= 50", "English letters only. The letters in wanted are distinct."], time="O(w + s)", space="O(w)")

E(id="pantry-label-spaces", title="Spaces on Pantry Labels", topic="backtracking", method="constraint-search", level="hard", leetcode="word-break-ii",
  statement="A label printer joined several words without spaces. Given the text `label` and a list of distinct allowed `words`, return every way to insert spaces so each resulting word is allowed. Use the whole label in order. A word may appear any number of times. Separate words with one space and return the sentences in any order. Return an empty list if no split works.",
  solution='''
def pantry_label_spaces(label, words):
    allowed = set(words)
    memo = {len(label): [""]}

    def sentences(start):
        if start not in memo:
            answers = []
            for end in range(start + 1, min(len(label), start + 10) + 1):
                word = label[start:end]
                if word in allowed:
                    for rest in sentences(end):
                        answers.append(word + " " + rest if rest else word)
            memo[start] = answers
        return memo[start]

    return sentences(0)''', second='''
def pantry_label_spaces(label, words):
    results = []
    def extend(offset, path):
        if offset == len(label):
            results.append(" ".join(path))
            return
        for word in words:
            if label.startswith(word, offset):
                extend(offset + len(word), path + [word])
    extend(0, [])
    return results''',
  compare="return_unordered", wrong=[(('word + " " + rest if rest else word','word + " " + rest'), "misread")],
  hints=["What remains after choosing the first word?", "Cache sentences by their starting position.", "Try each allowed prefix. Join it to every sentence for the remaining suffix, omitting the space when the suffix is empty."],
  shown=[["teatin",["te","tea","atin","tin"]],["ryerye",["rye"]]], whys=["The choices are ‘te atin’ and ‘tea tin’.","The single allowed word can be used twice."],
  more=lambda: [["q",["q"]],["q",["z"]],["mint",["mint","in"]],["mmmz",["m","mm"]],["abcdefghij"*2,["abcdefghij"]]] + [["v"*n,["v","vv","vvv"]] for n in (2,3,4,5,6,8)],
  limits=["1 <= len(label) <= 20", "1 to 1000 distinct words of length 1 to 10. All text uses lowercase English letters.", "Total answer length <= 100000."], time="O(n^2 * 2^n) worst case", space="O(n^2 * 2^n) worst case")

E(id="meter-tape-sum", title="Meter Tape Sum", topic="stack", method="matching-stack", level="medium", leetcode="add-two-numbers-ii",
  statement="Two meter tapes, `first` and `second`, each form a nonempty linked list of decimal digits. The most significant digit comes first. Return the head of a linked list giving their sum in the same order. Each tape, including the answer, has no leading zero unless it represents zero itself.",
  kinds=["list","list"], nodes_out=True, solution='''
def meter_tape_sum(first, second):
    def digits(node):
        stack = []
        while node:
            stack.append(node.val)
            node = node.next
        return stack

    left, right = digits(first), digits(second)
    head = None
    carry = 0
    while left or right or carry:
        total = carry
        if left:
            total += left.pop()
        if right:
            total += right.pop()
        carry, digit = divmod(total, 10)
        head = ListNode(digit, head)
    return head''', second='''
def meter_tape_sum(first, second):
    def read(node):
        number = 0
        while node:
            number = 10 * number + node.val
            node = node.next
        return number
    head = None
    for ch in reversed(str(read(first) + read(second))):
        head = ListNode(int(ch), head)
    return head''',
  wrong=[(("while left or right or carry:", "while left or right:"), "wrong_loop")],
  hints=["Which ends of the tapes must be added first?", "Collect the digits in two stacks.", "Pop a digit from each available stack. Prepend each result digit and keep going while a stack or a carry remains."],
  shown=[[[8,6],[3,7]],[[5,0,8],[2]]], whys=["86 plus 37 gives the digits 1, 2, 3.","508 plus 2 gives 510."],
  more=lambda: [[[0],[0]],[[0],[7,2]],[[9]*100,[1]],[[1],[8,9]],[[4,0],[6,0]]] + [[[r(1,9)]+[r(0,9) for _ in range(n)], [r(1,9),r(0,9)]] for n in (2,3,6,10,17,36)],
  limits=["1 to 100 nodes per input list.", "0 <= digit <= 9"], time="O(m + n)", space="O(m + n)")

E(id="quilt-square-count", title="Squares in a Quilt", topic="dynamic-programming", method="grid-dp", level="medium", leetcode="count-square-submatrices-with-all-ones",
  statement="A rectangular quilt pattern `cloth` marks blue patches with 1 and white patches with 0. Count all axis-aligned squares made entirely of blue patches. Count different positions or side lengths separately, including overlapping squares and single patches. Return zero if there are none.",
  solution='''
def quilt_square_count(cloth):
    above = [0] * (len(cloth[0]) + 1)
    count = 0
    for row in cloth:
        diagonal = 0
        for col, blue in enumerate(row, 1):
            old = above[col]
            # Each smaller side also gives a square ending here.
            above[col] = 1 + min(diagonal, old, above[col - 1]) if blue else 0
            count += above[col]
            diagonal = old
    return count''', second='''
def quilt_square_count(cloth):
    rows, cols = len(cloth), len(cloth[0])
    count = 0
    for top in range(rows):
        for left in range(cols):
            for side in range(1, min(rows-top, cols-left) + 1):
                if not all(cloth[i][j] for i in range(top, top+side)
                           for j in range(left, left+side)):
                    break
                count += 1
    return count''',
  wrong=[(("min(diagonal, old, above[col - 1])","min(old, above[col - 1])"), "misread")],
  hints=["How large a square can end at one patch?", "Track the largest square ending at each cell.", "A blue corner extends the smallest of its three neighboring squares by one. Add this side length because every shorter square at the same corner counts too."],
  shown=[[[[0,1],[1,1]]],[[[1,1,1,1],[1,1,1,1]]]], whys=["Only the three single blue patches count.","Eight singles and three squares of side two give eleven."],
  more=lambda: [[[[0]]],[[[1]]],[[[1,0,1,1]]],[[[1],[1],[0]]]] + [[[[r(0,1) for _ in range(w)] for _ in range(h)]] for h,w in ((3,4),(4,3),(5,7),(9,5),(12,11),(18,14))] + [[[[1]*100 for _ in range(100)]]],
  limits=["1 <= rows, columns <= 300", "Every cell is 0 or 1."], time="O(rows * columns)", space="O(columns)")

E(id="height-gap-pairs", title="Pairs of Display Heights", topic="hashing", method="counting", level="medium", leetcode="k-diff-pairs-in-an-array",
  statement="Given display heights `heights` measured relative to a shelf and a nonnegative `gap`, count distinct unordered pairs of height values whose absolute difference is exactly the gap. Each pair must use two different positions. Count a value pair only once, however often it occurs. Return zero if no pair qualifies.",
  solution='''
def height_gap_pairs(heights, gap):
    counts = collections.Counter(heights)
    if gap == 0:
        return sum(count >= 2 for count in counts.values())
    return sum(height + gap in counts for height in counts)''', second='''
def height_gap_pairs(heights, gap):
    pairs = set()
    for i, first in enumerate(heights):
        for j in range(i):
            other = heights[j]
            if abs(first - other) == gap:
                pairs.add((min(first, other), max(first, other)))
    return len(pairs)''',
  wrong=[(("count >= 2","count == 2"), "wrong_duplicates")],
  hints=["When can two equal heights form a pair?", "Count the occurrences of each height.", "For a positive gap, use each distinct height as the lower end once. For zero, require two occurrences of the same height."],
  shown=[[[8,5,8,2,11],3],[[-4,2,-4,-4],0]], whys=["The lower heights are 2, 5 and 8.","Only −4 occurs at least twice."],
  more=lambda: [[[2],0],[[2,9],0],[[1,1],0],[[-5,5],10],[[7,7,7],6]] + [[[r(-15,15) for _ in range(n)],n%5] for n in (4,7,11,18,39)] + [[list(range(10000)),13]],
  limits=["1 <= len(heights) <= 10000", "-10000000 <= height <= 10000000", "0 <= gap <= 10000000"], time="O(n) expected", space="O(n)")

E(id="sort-crate-slips", title="Sort the Crate Slips", topic="arrays", method="one-pass", level="medium", leetcode="reorder-data-in-log-files",
  statement="Each slip in `slips` starts with an identifier and a space. Its remaining words either all contain only lowercase English letters or all contain only decimal digits. Put the letter slips first, ordered lexicographically by their entire text after the identifier, then by identifier on ties. Keep digit slips in their original relative order. Return the full slip strings.",
  solution='''
def sort_crate_slips(slips):
    def sort_key(slip):
        tag, text = slip.split(" ", 1)
        if text[0].isdigit():
            return (1,)
        return (0, text, tag)
    # Stable sorting preserves the arrival order of all digit slips.
    return sorted(slips, key=sort_key)''', second='''
def sort_crate_slips(slips):
    letters = []
    digits = []
    for slip in slips:
        tag, text = slip.split(" ", 1)
        if text[0].isdigit():
            digits.append(slip)
        else:
            position = 0
            while position < len(letters) and letters[position] <= (text, tag):
                position += 1
            letters.insert(position, (text, tag))
    return [tag + " " + text for text, tag in letters] + digits''',
  wrong=[(("return (1,)","return (1, text, tag)"), "wrong_order")],
  hints=["Which comparisons matter for two digit slips?", "Use a stable sort with a compound key.", "Give all digit slips the same key. For letter slips compare the payload first and the identifier second."],
  shown=[[["k4 81","m oak","b oak","a 20"]],[["x tan dye","z tan"]]], whys=["The oak slips sort by identifier. The 81 slip stays ahead of the 20 slip.","The shorter payload tan comes first."],
  more=lambda: [[["j 0"]],[["m dry"]],[["z 90","a 01"]],[["u blue","t blue","v blue"]]] + [[["c%d %s" % (i,random.choice(["red","red clay","reed","84","7 1"])) for i in range(n)]] for n in (3,5,8,12,23,48,100)],
  limits=["1 <= len(slips) <= 100", "3 <= slip length <= 100. Words are separated by single spaces with no padding.", "Identifiers contain lowercase letters or digits. Each slip has at least one payload word."], time="O(n * L * log n)", space="O(n * L)")


E(id="toggle-card-totals", title="Toggle Cards", topic="others", method="bit-tricks", level="easy", leetcode="sum-of-all-subset-xor-totals",
  statement="Each card in `cards` has an integer printed on it. Choose any subset of card positions and combine its numbers with bitwise XOR. The empty choice gives zero. Return the sum of these results over all choices. Cards with the same number still occupy different positions.",
  solution='''
def toggle_card_totals(cards):
    available_bits = 0
    for card in cards:
        available_bits |= card
    # Toggling one card with a given bit pairs each even choice with an odd one.
    return available_bits * (1 << (len(cards) - 1))''', second='''
def toggle_card_totals(cards):
    totals = [0]
    for card in cards:
        totals += [value ^ card for value in totals]
    return sum(totals)''',
  wrong=[(("available_bits |= card","available_bits ^= card"), "misread")],
  hints=["How often does a particular bit survive the XOR?", "Pair subsets that differ by one chosen card carrying that bit.", "Each pair contributes the bit exactly once. Every bit present on any card therefore contributes to half of all subsets."],
  shown=[[[6,6]],[[2,4,8]]], whys=["Only the two single-card choices contribute, giving 12.","Each of the three bits appears in four subset results, giving 56."],
  more=lambda: [[[1]],[[20]],[[5,5,5]],[[1,2,3]],[[16,8]]] + [[[r(1,20) for _ in range(n)]] for n in (4,5,6,7,9,12)],
  limits=["1 <= len(cards) <= 12", "1 <= card <= 20"], time="O(n)", space="O(1)")

E(id="clock-face-gap", title="Clock Face Gap", topic="arrays", method="one-pass", level="medium", leetcode="minimum-time-difference",
  statement="A studio clock has a mark at every time listed in `marks`. Each string uses 24-hour HH:MM format. Return the fewest minutes separating any two listed entries around the clock, counting across midnight when shorter. Two entries at the same time have distance zero.",
  solution='''
def clock_face_gap(marks):
    seen = [False] * 1440
    for mark in marks:
        hour, minute = map(int, mark.split(":"))
        tick = 60 * hour + minute
        if seen[tick]:
            return 0
        seen[tick] = True
    ticks = [i for i in range(1440) if seen[i]]
    best = ticks[0] + 1440 - ticks[-1]
    for i in range(1, len(ticks)):
        best = min(best, ticks[i] - ticks[i - 1])
    return best''', second='''
def clock_face_gap(marks):
    ticks = [int(mark[:2]) * 60 + int(mark[3:]) for mark in marks]
    best = 1440
    for i, first in enumerate(ticks):
        for j in range(i):
            gap = abs(first - ticks[j])
            best = min(best, gap, 1440 - gap)
    return best''',
  wrong=[(("best = ticks[0] + 1440 - ticks[-1]","best = 1440"), "misread")],
  hints=["Which marks can be neighbors around the circle?", "Use one slot for each minute of the day.", "Check successive occupied slots and the gap around midnight. A repeated slot settles the answer immediately."],
  shown=[[["00:04","16:45","23:52"]],[["09:17","09:17","18:35"]]], whys=["From 23:52 to 00:04 is 12 minutes.","Two entries mark the same minute."],
  more=lambda: [[["06:00","18:00"]],[["00:00","00:01"]],[["23:00","00:00"]],[["15:20","15:24","08:55"]]] + [[[f"{t//60:02}:{t%60:02}" for t in random.sample(range(1440), n)]] for n in (3,6,11,23,45,80)] + [[["12:15"]*10000]],
  limits=["2 <= len(marks) <= 20000", "Hours range from 00 to 23 and minutes from 00 to 59."], time="O(n + 1440)", space="O(1440)")

E(id="shared-stall-picks", title="Shared Market Stall Picks", topic="hashing", method="hash-lookup", level="easy", leetcode="minimum-index-sum-of-two-lists",
  statement="Two shoppers rank market stalls from favorite to least favorite in `first` and `second`. Each list contains distinct names and they share at least one stall. For a shared stall, add its zero-based positions in the two lists. Return every stall with the smallest sum, in any order. Match names exactly.",
  solution='''
def shared_stall_picks(first, second):
    position = {name: i for i, name in enumerate(first)}
    best = len(first) + len(second)
    picks = []
    for j, name in enumerate(second):
        if name in position:
            score = j + position[name]
            if score < best:
                best = score
                picks = []
            if score == best:
                picks.append(name)
    return picks''', second='''
def shared_stall_picks(first, second):
    scores = [(i + second.index(name), name) for i, name in enumerate(first)
              if name in second]
    least = min(score for score, name in scores)
    return [name for score, name in scores if score == least]''',
  compare="return_unordered", wrong=[(("picks = []\n            if score", "picks = picks\n            if score"), "wrong_return")],
  hints=["How can you look up a stall's rank quickly?", "Map each first-list name to its position.", "Scan the second ranking and add the two positions for each match. Clear old winners on a lower sum and collect all ties."],
  shown=[[["Fig","Flax","Mint"],["Flax","Fig"]],[["Clay","Rice","Tea"],["Tea","Rice","Oats"]]], whys=["Fig and Flax both score one.","Tea and Rice both score two."],
  more=lambda: [[["Dye"],["Dye"]],[["Ash","Bee","Mud","Tea"],["Tea","Ash"]],[["Red","red"],["red"]],[["A B","AB"],["AB","A B"]]] + [[[chr(65+i) for i in range(n)],random.sample([chr(65+i) for i in range(n)],n)] for n in (3,5,7,10,15,22)],
  limits=["1 to 1000 names per list, each 1 to 30 characters.", "Names use English letters and spaces."], time="O(m + n) expected for bounded names", space="O(m)")

E(id="tile-pair-margin", title="Tile Pair Margin", topic="arrays", method="one-pass", level="easy", leetcode="maximum-product-difference-between-two-pairs",
  statement="Four distinct positions in `tiles` supply two pairs of numbered tiles. Multiply the numbers in each pair and subtract the second product from the first. Return the largest difference you can obtain. Equal numbers may be used when they come from different positions.",
  solution='''
def tile_pair_margin(tiles):
    low = next_low = float("inf")
    high = next_high = 0
    for tile in tiles:
        if tile <= low:
            low, next_low = tile, low
        elif tile < next_low:
            next_low = tile
        if tile >= high:
            high, next_high = tile, high
        elif tile > next_high:
            next_high = tile
    return high * next_high - low * next_low''', second='''
def tile_pair_margin(tiles):
    ordered = sorted(tiles)
    return ordered[-1] * ordered[-2] - ordered[0] * ordered[1]''',
  wrong=[(("low * next_low","low * low"), "wrong_duplicates")],
  hints=["With positive numbers, which pair gives the least product?", "Track the two largest and two smallest entries.", "Treat equal values at separate positions as separate entries. Subtract the product of the low pair from that of the high pair."],
  shown=[[[12,4,2,9]],[[6,6,6,6,6]]], whys=["12 times 9 minus 2 times 4 gives 100.","Every pair has product 36."],
  more=lambda: [[[1,1,2,2]],[[7,8,9,10]],[[9,8,7,6]],[[1,10000,10000,3]]] + [[[r(1,10000) for _ in range(n)]] for n in (5,8,12,19,37,86)],
  limits=["4 <= len(tiles) <= 10000", "1 <= tile <= 10000"], time="O(n)", space="O(1)")

E(id="shortest-bead-strip", title="Shortest Bead Strip", topic="hashing", method="counting", level="easy", leetcode="degree-of-an-array",
  statement="On a strip, `beads` lists the bead colors in order. Its degree is the largest number of occurrences of any one color. Return the length of the shortest nonempty contiguous piece whose degree equals that of the entire strip. Any color tied for most frequent can supply that degree.",
  solution='''
def shortest_bead_strip(beads):
    counts = {}
    first = {}
    degree = best = 0
    for i, color in enumerate(beads):
        first.setdefault(color, i)
        counts[color] = counts.get(color, 0) + 1
        width = i - first[color] + 1
        if counts[color] > degree:
            degree = counts[color]
            best = width
        elif counts[color] == degree:
            best = min(best, width)
    return best''', second='''
def shortest_bead_strip(beads):
    degree = max(collections.Counter(beads).values())
    def contains_degree(width):
        counts = collections.Counter(beads[:width])
        if max(counts.values()) == degree:
            return True
        for i in range(width, len(beads)):
            counts[beads[i-width]] -= 1
            counts[beads[i]] += 1
            if counts[beads[i]] == degree:
                return True
        return False
    low, high = 1, len(beads)
    while low < high:
        mid = (low + high) // 2
        if contains_degree(mid):
            high = mid
        else:
            low = mid + 1
    return low''',
  wrong=[(("min(best, width)","max(best, width)"), "misread")],
  hints=["What endpoints must a piece contain for a winning color?", "Track counts and first positions.", "At each occurrence, measure back to the first occurrence of that color. Replace the best width on a higher degree and minimize it on a tie."],
  shown=[[[7,3,9,9,7]],[[4,8,4,1,4,8]]], whys=["Color 9 reaches degree two within two beads.","All three 4s span five positions."],
  more=lambda: [[[0]],[[2,3,4]],[[7]*6],[[1,2,1,2,1,2]],[[49999,0,49999]]] + [[[r(0,12) for _ in range(n)]] for n in (5,10,22,38,71)] + [[list(range(12000))]],
  limits=["1 <= len(beads) <= 50000", "0 <= bead color < 50000"], time="O(n) expected", space="O(n)")

E(id="last-flash-width", title="Last Flash Width", topic="others", method="simulation", level="easy", leetcode="1-bit-and-2-bit-characters",
  statement="A lamp sends a sequence of signals as `bits`. A short signal is 0. A long signal is either 10 or 11. Read consecutive signals from left to right without gaps. The nonempty sequence ends in 0. Return True if its last signal is short, or False if the final zero belongs to a long signal.",
  solution='''
def last_flash_width(bits):
    start = 0
    while start < len(bits) - 1:
        start += 2 if bits[start] else 1
    return start == len(bits) - 1''', second='''
def last_flash_width(bits):
    ones = 0
    for i in range(len(bits) - 2, -1, -1):
        if bits[i] == 0:
            break
        ones += 1
    return ones % 2 == 0''',
  wrong=[(("return start == len(bits) - 1","return bits[-1] == 0"), "misread")],
  hints=["Can the first bit tell you a signal's length?", "Jump from the start of one signal to the next.", "A one consumes two bits and a zero consumes one. Check whether a jump lands exactly on the last bit."],
  shown=[[[0,1,1,0]],[[1,1,0,1,0]]], whys=["The signals are 0, 11 and 0.","The signals are 11, 0 and 10."],
  more=lambda: [[[0]],[[1,0]],[[0,0]],[[1,1,0]],[[0,0,1,0]]] + [[[r(0,1) for _ in range(n)]+[0]] for n in (5,8,13,20,55,110)],
  limits=["1 <= len(bits) <= 1000", "Every element is 0 or 1. The final element is 0."], time="O(n)", space="O(1)")


E(id="prune-dry-buds", title="Prune Dry Buds", topic="trees", method="tree-depth-first", level="medium", leetcode="delete-leaves-with-a-given-value",
  statement="A plant grows as a binary tree with root `root`. Each node carries a numbered tag. Remove every leaf whose tag equals `target`. A leaf has no children. Keep removing matching leaves exposed by earlier cuts until no more qualify. Return the remaining root, or an empty tree if the whole plant disappears. Keep the left and right positions of surviving branches.",
  kinds=["tree",None], nodes_out=True, solution='''
def prune_dry_buds(root, target):
    # Revisit each node after both of its children have been pruned.
    pending = [(root, None, False)]
    while pending:
        node, parent, visited = pending.pop()
        if not visited:
            pending.append((node, parent, True))
            for child in (node.left, node.right):
                if child:
                    pending.append((child, node, False))
        elif node.val == target and not node.left and not node.right:
            if parent is None:
                return None
            if parent.left is node:
                parent.left = None
            else:
                parent.right = None
    return root''', second='''
def prune_dry_buds(root, target):
    while root:
        changed = False
        if root.val == target and not root.left and not root.right:
            return None
        nodes = [root]
        while nodes:
            node = nodes.pop()
            for side in ("left", "right"):
                child = getattr(node, side)
                if child:
                    if child.val == target and not child.left and not child.right:
                        setattr(node, side, None)
                        changed = True
                    else:
                        nodes.append(child)
        if not changed:
            break
    return root''',
  wrong=[(("not node.left and not node.right","(not node.left or not node.right)"), "misread")],
  hints=["When can a node become a leaf for the first time?", "Process both children before testing the parent.", "Use a stack to revisit each node after its descendants. Disconnect a matching node only when both child links are empty."],
  shown=[[[7,4,7,None,None,7],7],[[6,None,6,6],6]], whys=["The two 7s on the right disappear. The root still has its child 4.","Each cut exposes another 6 until the plant is gone."],
  more=lambda: [[[1],1],[[2],1],[[5,5,5],5],[[2,4,3],4],[[3,None,4,None,5],4]] + [[[r(1,4) for _ in range(n)],3] for n in (4,8,13,21,49)] + [[[8,None]*1499+[8],8]],
  limits=["1 to 3000 nodes in the input tree.", "1 <= tag, target <= 1000"], time="O(n)", space="O(height)")

E(id="tiered-seed-trays", title="Tiered Seed Trays", topic="dynamic-programming", method="grid-dp", level="medium", leetcode="champagne-tower",
  statement="A greenhouse has 100 triangular rows of water trays. Row 0 has one tray. Row r has r+1 trays, numbered from 0 on the left. Pour `water` units into the top tray. Each tray holds one unit and sends half of any excess to each of the two trays immediately below it, at its own index and the next index. Excess from the bottom row drains away. Return the fraction full in tray `slot` of `row` after flow stops, rounded to 9 decimal places. A dry tray gives 0 and a full one gives 1.",
  solution='''
def tiered_seed_trays(water, row, slot):
    amounts = [float(water)]
    for _ in range(row):
        below = [0.0] * (len(amounts) + 1)
        for i, amount in enumerate(amounts):
            share = max(0.0, amount - 1) / 2
            below[i] += share
            below[i + 1] += share
        amounts = below
    return round(min(1.0, amounts[slot]), 9)''', second='''
def tiered_seed_trays(water, row, slot):
    @functools.lru_cache(None)
    def incoming(level, col):
        if col < 0 or col > level:
            return 0
        if level == 0:
            return water
        left = max(0, incoming(level - 1, col - 1) - 1)
        right = max(0, incoming(level - 1, col) - 1)
        return (left + right) / 2
    return round(min(1.0, incoming(row, slot)), 9)''',
  wrong=[(("below[i + 1] += share","below[i + 1] = 0.0"), "misread")],
  hints=["How much of the incoming water can leave a tray?", "Simulate the rows in order.", "Reserve one unit in each tray and split any positive remainder equally. Add contributions from both parents before processing the next row."],
  shown=[[5,2,1],[8,2,0]], whys=["Each tray in row 1 receives two units and sends half a unit to the center, filling it.","The outer tray receives 1.25 units and holds one."],
  more=lambda: [[0,0,0],[1,0,0],[1,1,0],[2,1,1],[6,2,2],[18,4,1],[30,5,3],[70,7,2],[999,15,4],[1000000000,99,49],[0,99,99],[1000000000,31,0]],
  limits=["0 <= water <= 1000000000, an integer.", "0 <= slot <= row < 100"], time="O((row + 1)^2)", space="O(row + 1)")

E(id="orchard-fork-route", title="Route Through Orchard Forks", topic="trees", method="tree-depth-first", level="medium", leetcode="step-by-step-directions-from-a-binary-tree-node-to-another",
  statement="Orchard paths form a rooted binary tree `root`. Each junction has a distinct number. Starting at junction `start`, return the shortest route to junction `finish` as a string. Write U for a step to the parent, L to the left child and R to the right child. Both junctions exist and are distinct. The tree gives a unique shortest route.",
  kinds=["tree",None,None], solution='''
def orchard_fork_route(root, start, finish):
    parent = {root.val: (None, "")}
    pending = [root]
    while pending:
        node = pending.pop()
        for child, step in ((node.left, "L"), (node.right, "R")):
            if child:
                parent[child.val] = (node.val, step)
                pending.append(child)

    def root_path(value):
        path = []
        while value != root.val:
            value, step = parent[value]
            path.append(step)
        return path[::-1]

    source = root_path(start)
    target = root_path(finish)
    shared = 0
    while shared < min(len(source), len(target)) and source[shared] == target[shared]:
        shared += 1
    return "U" * (len(source) - shared) + "".join(target[shared:])''', second='''
def orchard_fork_route(root, start, finish):
    edges = collections.defaultdict(list)
    stack = [root]
    while stack:
        node = stack.pop()
        for child, move in ((node.left, "L"), (node.right, "R")):
            if child:
                edges[node.val].append((child.val, move))
                edges[child.val].append((node.val, "U"))
                stack.append(child)
    queue = collections.deque([start])
    previous = {start: None}
    while queue:
        value = queue.popleft()
        if value == finish:
            break
        for neighbor, move in edges[value]:
            if neighbor not in previous:
                previous[neighbor] = (value, move)
                queue.append(neighbor)
    moves = []
    while finish != start:
        finish, move = previous[finish]
        moves.append(move)
    return "".join(reversed(moves))''',
  wrong=[(('len(source) - shared','len(source)'), "wrong_start")],
  hints=["Where do the two paths from the root stop agreeing?", "Find both root paths and discard their common prefix.", "Every remaining step on the start path must be undone with U. Then append the remaining left and right steps on the destination path."],
  shown=[[[4,2,1,3,5],3,5],[[3,None,1,2],3,2]], whys=["Go up from 3 to 2 and right to 5.","The path goes right to 1 and left to 2."],
  more=lambda: [[[2,1],1,2],[[1,None,2],1,2],[[2,3,1],3,1],[[4,2,None,1,3],3,4]] + [[random.sample(range(1,n+1),n),1,n] for n in (5,8,11,16,28,53)] + [[[item for i in range(1,4000) for item in (i,None)]+[4000],4000,2000]],
  limits=["2 <= number of nodes <= 100000", "Node numbers are exactly 1 through the number of nodes."], time="O(n)", space="O(n)")

E(id="kiln-day-peaks", title="Daily Kiln Settings", topic="dynamic-programming", method="interval-dp", level="hard", leetcode="minimum-difficulty-of-a-job-schedule",
  statement="A potter fires batches in the order given by `heat`. Each batch belongs to exactly one of `days` consecutive working days. Each day must take at least one batch, and its cost is the highest heat setting among that day's batches. Return the smallest possible sum of daily costs. Return -1 if there are too few batches to fill all days.",
  solution='''
def kiln_day_peaks(heat, days):
    n = len(heat)
    if days > n:
        return -1
    previous = [0] + [float("inf")] * n
    for day in range(1, days + 1):
        current = [float("inf")] * (n + 1)
        for end in range(day, n + 1):
            peak = 0
            # Try every possible first batch of the final day.
            for start in range(end - 1, day - 2, -1):
                peak = max(peak, heat[start])
                current[end] = min(current[end], previous[start] + peak)
        previous = current
    return previous[n]''', second='''
def kiln_day_peaks(heat, days):
    if len(heat) < days:
        return -1
    best = float("inf")
    for cuts in itertools.combinations(range(1, len(heat)), days - 1):
        start = total = 0
        for end in cuts + (len(heat),):
            total += max(heat[start:end])
            start = end
        best = min(best, total)
    return best''',
  wrong=[(("peak = max(peak, heat[start])","peak = heat[start]"), "misread")],
  hints=["If the final day's first batch were known, what would remain?", "Track the least cost for each prefix and day count.", "Scan possible final-day starts backward, updating the peak as the day grows. Add each peak to the best cost for the earlier days and keep the minimum."],
  shown=[[[3,8,2,9,4],2],[[4,0],3]], whys=["Use the first batch alone and fire the rest together. This costs 3 + 9 = 12.","Two batches cannot fill three days."],
  more=lambda: [[[0],1],[[1000],1],[[8,3,5],3],[[0,0,0],2],[[9,9,9,9],3],[[3,8,2,9,4],1]] + [[[r(0,50) for _ in range(n)],3] for n in (6,8,10,13,16)] + [[[r(900,1000) for _ in range(300)],10]],
  limits=["1 <= len(heat) <= 300", "0 <= setting <= 1000", "1 <= days <= 10"], time="O(days * n^2)", space="O(n)")

E(id="level-mosaic-tiles", title="Level the Mosaic Tiles", topic="greedy", method="sort-then-pick", level="medium", leetcode="minimum-operations-to-make-a-uni-value-grid",
  statement="In the rectangular mosaic `tiles`, each number is a tile height. One adjustment raises or lowers one tile by exactly `step`. Return the fewest adjustments needed to bring all tiles to the same height. The final height is yours to choose. Return zero for an already level mosaic and -1 when no common height is reachable.",
  solution='''
def level_mosaic_tiles(tiles, step):
    heights = sorted(value for row in tiles for value in row)
    target = heights[len(heights) // 2]
    moves = 0
    for height in heights:
        distance = abs(height - target)
        if distance % step:
            return -1
        moves += distance // step
    return moves''', second='''
def level_mosaic_tiles(tiles, step):
    counts = collections.Counter(value for row in tiles for value in row)
    low, high = min(counts), max(counts)
    if any((height - low) % step for height in counts):
        return -1
    return min(sum(count * (abs(height - target) // step)
                   for height, count in counts.items())
               for target in range(low, high + 1, step))''',
  wrong=[(("heights[len(heights) // 2]","heights[0]"), "misread")],
  hints=["What stays the same when you change a height by one step?", "Check remainders and aim for a median.", "Different remainders can never meet. For equal remainders, a median minimizes the sum of distances, and each adjustment covers one step of distance."],
  shown=[[[[7,19,13],[4,10,7]],3],[[[10],[15],[18]],5]], whys=["A final height of 7 takes 0 + 4 + 2 + 1 + 1 + 0 = 8 adjustments.","18 and 10 have different remainders after division by 5."],
  more=lambda: [[[[1]],10000],[[[4,4,4]],6],[[[1,10000]],9999],[[[6],[10]],2],[[[2,5],[5,5]],3]] + [[[[2+3*r(0,30) for _ in range(w)] for _ in range(h)],3] for h,w in ((2,3),(3,4),(5,5),(7,4),(6,9))] + [[[list(range(1,10001))],1]],
  limits=["1 <= rows * columns <= 100000", "1 <= height, step <= 10000"], time="O(n log n) for n tiles", space="O(n)")

