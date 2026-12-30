import random

r = random.randint
P = []


def E(**k):
    P.append(k)


def singles(*values):
    return [[value] for value in values]


def branch_cases():
    return singles([], [0], [8, 8], [1, None, -2], [7, 5, 9],
                   [2, 1, None, 0], [6, None, 2, 4], [-1, -2, -3],
                   [4, 5, 6, None, 7, 8], [3] * 15, list(range(31)))


E(id="closet-packing-order", title="Closet Packing Order", topic="trees", method="tree-depth-first",
  level="easy", leetcode="binary-tree-postorder-traversal", kinds=["tree"],
  statement="A closet organizer has a left and a right compartment, each of which can hold another organizer. Given its binary tree `root`, list the number on every node in packing order. Finish the left subtree, then the right subtree, then the node itself. Keep repeated numbers. Return an empty list for an empty closet.",
  solution='''
def closet_packing_order(root):
    packed = []
    def pack(node):
        if node:
            pack(node.left)
            pack(node.right)
            packed.append(node.val)
    pack(root)
    return packed''', second='''
def closet_packing_order(root):
    pending = [root]
    reverse_order = []
    while pending:
        node = pending.pop()
        if node:
            reverse_order.append(node.val)
            pending.extend([node.left, node.right])
    return reverse_order[::-1]''',
  wrong=[(("pack(node.left)\n            pack(node.right)", "pack(node.right)\n            pack(node.left)"), "wrong_order")],
  hints=["When is a compartment ready to close?", "Use a depth-first traversal.", "Visit each child before recording its parent. Start with the left child at every fork."],
  shown=singles([8, 4, 6, None, 1], [9, None, 9]), whys=["Pack 1 before 4, then 6 before closing 8.", "Both compartments carry 9."],
  more=branch_cases, limits=["0 to 100 nodes, each numbered from -100 to 100."], time="O(n)", space="O(h) auxiliary for height h")

E(id="canopy-inspection-sheets", title="Canopy Inspection Sheets", topic="trees", method="tree-level-order",
  level="medium", leetcode="binary-tree-level-order-traversal-ii", kinds=["tree"],
  statement="A gardener records the number on each fork of a binary tree `root`. Make one list per depth. Return the deepest list first and the root's list last. Within each depth read from left to right, keeping duplicates and skipping missing forks. An empty tree gives an empty list.",
  solution='''
def canopy_inspection_sheets(root):
    rows = []
    layer = [root] if root else []
    while layer:
        rows.append([node.val for node in layer])
        layer = [child for node in layer for child in (node.left, node.right) if child]
    rows.reverse()
    return rows''', second='''
def canopy_inspection_sheets(root):
    rows = []
    stack = [(root, 0)]
    while stack:
        node, depth = stack.pop()
        if node:
            if depth == len(rows):
                rows.append([])
            rows[depth].append(node.val)
            stack.extend([(node.right, depth + 1), (node.left, depth + 1)])
    return rows[::-1]''',
  wrong=[(("rows.reverse()", "# keep discovery order"), "wrong_order")],
  hints=["Which forks belong on the same sheet?", "Visit the tree one level at a time.", "Collect children in left-to-right order for the next sheet. Reverse the stack of completed sheets."],
  shown=singles([5, 7, 3, None, 2, 8], [-8]), whys=["The deepest sheet reads 2, 8. The next reads 7, 3.", "The root fills the only sheet."],
  more=branch_cases, limits=["0 to 2000 nodes, each numbered from -1000 to 1000."], time="O(n)", space="O(n)")

E(id="stencil-letter-swap", title="Awning Lettering", topic="arrays", method="one-pass",
  level="easy", leetcode="detect-capital",
  statement="A sign painter checks one nonempty English word `label`. Return True if every letter is uppercase, every letter is lowercase, or just the first letter is uppercase. Return False for any other pattern.",
  solution='''
def stencil_letter_swap(label):
    return label.isupper() or label.islower() or label.istitle()''', second='''
def stencil_letter_swap(label):
    capitals = sum("A" <= letter <= "Z" for letter in label)
    if capitals in (0, len(label)):
        return True
    return capitals == 1 and label[0].isupper()''',
  wrong=[((" or label.istitle()", ""), "misread")],
  hints=["What are the three acceptable styles?", "Test each whole-word pattern.", "A word of letters in title case starts with one capital followed by lowercase letters. Also allow either uniform case."],
  shown=singles("Brass", "paTio"), whys=["Only the B is uppercase.", "The T is a capital inside a lowercase word."],
  more=lambda: singles("Z", "q", "AB", "aB", "Rd", "ink", "NEON", "AZa", "abC", "a" * 99 + "Z"),
  limits=["1 to 100 uppercase or lowercase English letters."], time="O(n)", space="O(1)")

E(id="letterpress-sticker-run", title="Letterpress Sticker Run", topic="hashing", method="counting",
  level="easy", leetcode="maximum-number-of-balloons",
  statement="A printer cuts individual lowercase letters from `sheet`. Each sticker must spell exactly `balloon`. Rearrange letters freely, but use each cutout at most once. Return the largest number of complete stickers, or zero if the first sticker cannot be finished.",
  solution='''
def letterpress_sticker_run(sheet):
    stock = collections.Counter(sheet)
    return min(stock["b"], stock["a"], stock["l"] // 2, stock["o"] // 2, stock["n"])''',
  second='''
def letterpress_sticker_run(sheet):
    piles = {}
    for letter in sheet:
        piles.setdefault(letter, []).append(letter)
    stickers = 0
    while True:
        for letter in "balloon":
            if not piles.get(letter):
                return stickers
            piles[letter].pop()
        stickers += 1''',
  wrong=[(('stock["l"] // 2', 'stock["l"]'), "wrong_duplicates")],
  hints=["Which letters appear twice on a sticker?", "Count the available copies of each required letter.", "Divide each count by the number needed per sticker, rounding down. The smallest result limits the whole run."],
  shown=singles("onlobaxl", "aboon"), whys=["Discard x and rearrange the other seven letters.", "There are no l cutouts."],
  more=lambda: singles("b", "baloon", "ballon", "alloon", "blloon", "balloo", "balloon"*3, "l"*50, "balloon"*4+"baloon", "noollab"*11),
  limits=["1 to 10000 lowercase English letters."], time="O(n)", space="O(1)")

E(id="orchard-fair-placards", title="Orchard Fair Placards", topic="greedy", method="sort-then-pick",
  level="easy", leetcode="relative-ranks",
  statement="At a fruit fair each stall earns a distinct integer in `scores`. Higher scores place first. Return one text placard per stall in the original input order. Places 1, 2 and 3 read exactly `Gold Medal`, `Silver Medal` and `Bronze Medal`. For every later place use its decimal number as text.",
  solution='''
def orchard_fair_placards(scores):
    medals = ["Gold Medal", "Silver Medal", "Bronze Medal"]
    labels = {}
    for place, score in enumerate(sorted(scores, reverse=True), 1):
        labels[score] = medals[place - 1] if place <= 3 else str(place)
    return [labels[score] for score in scores]''', second='''
def orchard_fair_placards(scores):
    labels = []
    medals = {1: "Gold Medal", 2: "Silver Medal", 3: "Bronze Medal"}
    for score in scores:
        place = 1 + sum(other > score for other in scores)
        labels.append(medals.get(place, str(place)))
    return labels''',
  wrong=[(("reverse=True", "reverse=False"), "wrong_order")],
  hints=["Which stall receives the first placard?", "Sort scores from largest to smallest.", "Associate each score with its label as you walk the sorted list. Look up labels in the original order."],
  shown=singles([27, 54, 13, 48], [82]), whys=["54 wins gold, 48 silver, 27 bronze, and 13 gets 4.", "The lone stall wins gold."],
  more=lambda: [ [random.sample(range(1000001), n)] for n in (2,3,4,5,6,8,11,20,47,5000)],
  limits=["1 to 5000 distinct scores from 0 to 1000000."], time="O(n log n)", space="O(n)")

E(id="locker-inspection-tabs", title="Locker Inspection Tabs", topic="others", method="number-theory",
  level="medium", leetcode="bulb-switcher",
  statement="Lockers numbered 1 through `n` each start with a hidden tab. On pass number d, flip the tab on every locker whose number is divisible by d. A flip switches between hidden and visible. Run passes 1 through n and return the number of visible tabs. With no lockers return zero.",
  solution='''
def locker_inspection_tabs(n):
    # Only square numbers have an unpaired divisor.
    low, high = 0, n
    while low < high:
        middle = (low + high + 1) // 2
        if middle * middle <= n:
            low = middle
        else:
            high = middle - 1
    return low''', second='''
def locker_inspection_tabs(n):
    count = 0
    while (count + 1) ** 2 <= n:
        count += 1
    return count''',
  wrong=[(("middle * middle <= n", "middle * middle < n"), "off_by_one")],
  hints=["Which passes visit a particular locker?", "Pair each divisor with the quotient it leaves.", "Pairs flip the tab twice. A square has one divisor paired with itself, so count the positive squares up to the last locker."],
  shown=singles(18, 8), whys=["Tabs 1, 4, 9 and 16 stay visible.", "Only tabs 1 and 4 stay visible."],
  more=lambda: singles(0,1,2,15,16,17,48,49,50,99980001,10**9),
  limits=["0 <= n <= 1000000000"], time="O(log(n + 2))", space="O(1)")

E(id="pottery-rack-spacing", title="Pottery Rack Spacing", topic="greedy", method="sort-then-pick",
  level="easy", leetcode="can-make-arithmetic-progression-from-sequence",
  statement="A potter can reorder the integer height marks in `marks`. Return True if some ordering uses the same signed difference from each mark to the next. Use every mark exactly once. A difference of zero is allowed, and two marks always work.",
  solution='''
def pottery_rack_spacing(marks):
    ordered = sorted(marks)
    gap = ordered[1] - ordered[0]
    return all(right - left == gap for left, right in zip(ordered, ordered[1:]))''',
  second='''
def pottery_rack_spacing(marks):
    first, last = min(marks), max(marks)
    if first == last:
        return True
    gap, remainder = divmod(last - first, len(marks) - 1)
    if remainder:
        return False
    return set(marks) == set(range(first, last + 1, gap))''',
  wrong=[(("== gap", "<= gap"), "misread")],
  hints=["What would the marks look like in increasing order?", "Sort the marks and examine the gaps.", "Take the first gap as the target. Every later adjacent pair must have exactly that gap."],
  shown=singles([11,-1,5,17], [2,9,13]), whys=["In order the marks rise by 6 each time.", "The two gaps are 7 and 4."],
  more=lambda: singles([0,0],[-8,19],[3]*7,[5,5,6],[-7,-3,-1],[7,3,-1,-5],[1,3,3,7],[0,1,4,5],list(range(84,-1,-7)),[10**6,0,-10**6]),
  limits=["2 to 1000 marks, each from -1000000 to 1000000."], time="O(n log n)", space="O(n)")

E(id="warehouse-counter-strips", title="Warehouse Counter Strips", topic="arrays", method="one-pass",
  level="easy", leetcode="add-to-array-form-of-integer",
  statement="A warehouse counter shows a nonnegative integer as a list of decimal `digits`, most significant first. Add the positive integer `delivery` and return the sum in the same digit-list format. The input and output have no leading zeros, except that zero itself is [0].",
  solution='''
def warehouse_counter_strips(digits, delivery):
    backwards = []
    carry = delivery
    for digit in reversed(digits):
        carry, units = divmod(digit + carry, 10)
        backwards.append(units)
    while carry:
        carry, units = divmod(carry, 10)
        backwards.append(units)
    return backwards[::-1]''', second='''
def warehouse_counter_strips(digits, delivery):
    result = digits[:]
    for _ in range(delivery):
        position = len(result) - 1
        while position >= 0 and result[position] == 9:
            result[position] = 0
            position -= 1
        if position < 0:
            result.insert(0, 1)
        else:
            result[position] += 1
    return result''',
  wrong=[(("while carry:", "if carry:"), "misread")],
  hints=["Which digit receives the units of the delivery first?", "Carry the quotient as you move left.", "Add the current digit to the carry. Save the remainder modulo ten, then continue with the quotient. Unpack any remaining carry after the first digit."],
  shown=[[[7,8,6],35],[[2],406]], whys=["786 plus 35 is 821.", "2 plus 406 is 408."],
  more=lambda: [[[0],1],[[0],10000],[[9],9],[[9,9],1],[[1,0,0],82],[[6],9999],[[8,9,9,9],2],[[1,2],900],[[3,4,5],10],[[9]*10000,1]],
  limits=["1 to 10000 digits, each from 0 to 9.", "1 <= delivery <= 10000"], time="O(n + log(delivery + 1))", space="O(n + log(delivery + 1))")

def route_cases():
    cases = []
    for length in (1,2,3,4,5,6,8,10,25,100):
        edges = [[f"Desk {chr(65 + i // 26)}{chr(65 + i % 26)}",
                  f"Desk {chr(65 + (i+1) // 26)}{chr(65 + (i+1) % 26)}"] for i in range(length)]
        random.shuffle(edges)
        cases.append([edges])
    return cases


E(id="parcel-handoff-desk", title="Parcel Handoff Desk", topic="hashing", method="hash-lookup",
  level="easy", leetcode="destination-city",
  statement="Each pair in `handoffs` gives a sending desk followed by a receiving desk. The pairs describe one directed chain of distinct desks with no cycle, but the pairs can arrive in any order. Return the name of its unique final desk.",
  solution='''
def parcel_handoff_desk(handoffs):
    senders = {sender for sender, receiver in handoffs}
    for sender, receiver in handoffs:
        if receiver not in senders:
            return receiver''', second='''
def parcel_handoff_desk(handoffs):
    onward = dict(handoffs)
    desk = handoffs[0][0]
    while desk in onward:
        desk = onward[desk]
    return desk''',
  wrong=[(("return receiver", "return sender"), "wrong_return")],
  hints=["What role never appears beside the last desk's name?", "Collect the sending desks in a set.", "Check each receiver against the set. Only the final receiver never sends the parcel onward."],
  shown=singles([["Indigo","Moss"],["Ash","Indigo"]],[["West Wing","East Wing"]]), whys=["Ash sends to Indigo, which sends to Moss.", "East Wing receives the only parcel handoff."],
  more=route_cases, limits=["1 to 100 pairs. Each desk name has 1 to 10 English letters or spaces. Names are case-sensitive."], time="O(n)", space="O(n)")

E(id="woven-label-swap", title="Woven Label Swap", topic="arrays", method="one-pass",
  level="easy", leetcode="check-if-one-string-swap-can-make-strings-equal",
  statement="Two woven labels `first` and `second` have equal length. You may swap the letters at two positions of one label at most once. Return True if the labels can then match exactly. Labels that already match need no swap.",
  solution='''
def woven_label_swap(first, second):
    differences = []
    for a, b in zip(first, second):
        if a != b:
            differences.append((a, b))
            if len(differences) > 2:
                return False
    if not differences:
        return True
    return len(differences) == 2 and differences[0] == differences[1][::-1]''',
  second='''
def woven_label_swap(first, second):
    if first == second:
        return True
    letters = list(first)
    for i in range(len(letters)):
        for j in range(i):
            letters[i], letters[j] = letters[j], letters[i]
            if "".join(letters) == second:
                return True
            letters[i], letters[j] = letters[j], letters[i]
    return False''',
  wrong=[((" and differences[0] == differences[1][::-1]", ""), "misread")],
  hints=["How many positions can one swap repair?", "Track the positions where the labels disagree.", "Accept a perfect match immediately. Otherwise there must be two mismatches, with their letters in opposite orders."],
  shown=[["spool","sloop"],["loom","loam"]], whys=["Exchange p and l in the first label.", "One mismatched letter cannot be repaired by swapping."],
  more=lambda: [["a","a"],["a","b"],["ab","ba"],["ab","cd"],["abcd","badc"],["aabb","abab"],["aa","aa"],["abcd","abdc"],["abc","cab"],["weave","weave"],["a"*99+"b","b"+"a"*99]],
  limits=["1 to 100 lowercase English letters per label."], time="O(n)", space="O(1)")

E(id="proofreader-cancel-marks", title="Proofreader Cancel Marks", topic="stack", method="matching-stack",
  level="easy", leetcode="clear-digits",
  statement="In a proofreader's strip `text`, process the leftmost remaining digit first. Remove that digit and the nearest remaining letter to its left. Every digit is guaranteed to have such a letter when its turn comes. Return the surviving letters in order, or the empty string if all disappear. A digit's value does not affect the deletion.",
  solution='''
def proofreader_cancel_marks(text):
    kept = []
    for symbol in text:
        if symbol.isdigit():
            kept.pop()
        else:
            kept.append(symbol)
    return "".join(kept)''', second='''
def proofreader_cancel_marks(text):
    owed = 0
    backwards = []
    for symbol in reversed(text):
        if symbol.isdigit():
            owed += 1
        elif owed:
            owed -= 1
        else:
            backwards.append(symbol)
    return "".join(reversed(backwards))''',
  wrong=[(("kept.pop()", "kept.pop(0)"), "wrong_order")],
  hints=["Which saved letter is closest to the current digit?", "Keep surviving letters on a stack.", "Push each new letter. On a digit, discard the top letter and leave the digit out of the result."],
  shown=singles("ink7pad0", "xy58"), whys=["7 cancels k and 0 cancels d, leaving inpa.", "5 cancels y, then 8 cancels x."],
  more=lambda: singles("a","t0","mat","ab1","a1b2","desk34","good0day7","quill12345","a"*50+"9"*50,"m2n","zero0ink"),
  limits=["1 to 100 characters, each a lowercase English letter or a decimal digit."], time="O(n)", space="O(n)")

E(id="shared-studio-shifts", title="Shared Studio Shifts", topic="graphs", method="breadth-first-search",
  level="medium", leetcode="possible-bipartition",
  statement="A studio has `n` members numbered 1 through n. Each pair in `conflicts` lists two members who must work different shifts. Return True if every member can be assigned to one of two shifts while respecting every pair. Either shift may be empty. With no conflicts the answer is True.",
  solution='''
def shared_studio_shifts(n, conflicts):
    neighbors = [[] for _ in range(n + 1)]
    for a, b in conflicts:
        neighbors[a].append(b)
        neighbors[b].append(a)
    shift = {}
    for start in range(1, n + 1):
        if start in shift:
            continue
        shift[start] = 0
        queue = collections.deque([start])
        while queue:
            member = queue.popleft()
            for other in neighbors[member]:
                if other not in shift:
                    shift[other] = 1 - shift[member]
                    queue.append(other)
                elif shift[other] == shift[member]:
                    return False
    return True''', second='''
def shared_studio_shifts(n, conflicts):
    # Member i and i+n represent opposite shift choices.
    parent = list(range(2 * n + 1))
    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, b in conflicts:
        parent[root(a)] = root(b + n)
        parent[root(b)] = root(a + n)
    return all(root(i) != root(i + n) for i in range(1, n + 1))''',
  wrong=[(("for start in range(1, n + 1):", "for start in [1]:"), "wrong_loop")],
  hints=["What does one member's shift tell you about a neighbor?", "Color each connected component with two alternating colors.", "Assign the opposite shift when you first reach a neighbor. If two neighbors already share a shift, the assignments are impossible. Start again at each unassigned member."],
  shown=[[5,[[2,3],[3,5],[2,5]]],[5,[[1,4],[2,4],[2,5]]]], whys=["Members 2, 3 and 5 conflict in every pairing.", "Members 1 and 2 can work together opposite 4 and 5. Member 3 can join either shift."],
  more=lambda: [[1,[]],[2,[]],[2,[[1,2]]],[6,[[1,2],[4,5],[5,6]]],[4,[[1,2],[2,3],[3,4],[1,4]]],[6,[[1,2],[2,3],[3,4],[4,5],[1,5]]]] + [[n,[[i,i+1] for i in range(1,n)]] for n in (7,11,18,32,2000)],
  limits=["1 <= n <= 2000. At most 10000 distinct pairs [a,b], with 1 <= a < b <= n."], time="O(n + number of conflicts)", space="O(n + number of conflicts)")

E(id="loom-window-catalog", title="Loom Window Catalog", topic="others", method="bit-tricks",
  level="medium", leetcode="check-if-a-string-contains-all-binary-codes-of-size-k",
  statement="A loom records its switches as a binary string `strip`. Return True if every possible string of exactly `k` bits occurs somewhere as a contiguous piece of the strip. Leading zeros count and pieces may overlap. If any pattern is missing, return False.",
  solution='''
def loom_window_catalog(strip, k):
    needed = 1 << k
    if len(strip) - k + 1 < needed:
        return False
    mask = needed - 1
    seen = set()
    window = 0
    for end, bit in enumerate(strip):
        # The mask drops the bit that just left the window.
        window = ((window << 1) | int(bit)) & mask
        if end + 1 >= k:
            seen.add(window)
    return len(seen) == needed''', second='''
def loom_window_catalog(strip, k):
    if len(strip) - k + 1 < 2 ** k:
        return False
    for number in range(2 ** k):
        pattern = format(number, "b").zfill(k)
        if pattern not in strip:
            return False
    return True''',
  wrong=[(("end + 1 >= k", "end + 1 > k"), "off_by_one")],
  hints=["How many different patterns must a complete catalog hold?", "Slide a window and track distinct bit patterns.", "Shift the previous bits left, add the new bit, and keep only the last k bits. Start recording once the window is full."],
  shown=[["11001",2],["101101",2]], whys=["The four windows are 11, 10, 00 and 01.", "There is no 00 window."],
  more=lambda: [["1",1],["0",2],["01",1],["10",1],["1111",2],["00110",2],["10101",2],["0001011100",3],["00010111000",3],["0"*80,20],["".join(format(i,"012b") for i in range(4096)),12]],
  limits=["1 to 500000 bits; 1 <= k <= 20."], time="O(n)", space="O(2^k)")

E(id="parade-banner-chant", title="Parade Banner Chant", topic="others", method="simulation",
  level="easy", leetcode="goat-latin",
  statement="Turn a banner's `sentence` into a chant. For each word starting with a vowel (a, e, i, o, u in either case), leave its letters in place. For every other word move its first letter to the end. Then append lowercase ma and one lowercase a for each position up to and including that word's position, counting from 1. Preserve original letter case and join the words with single spaces.",
  solution='''
def parade_banner_chant(sentence):
    chant = []
    for position, word in enumerate(sentence.split(), 1):
        if word[0].lower() not in "aeiou":
            word = word[1:] + word[0]
        chant.append(word + "ma" + "a" * position)
    return " ".join(chant)''', second='''
def parade_banner_chant(sentence):
    pieces = []
    suffix = "ma"
    start = 0
    for end, letter in enumerate(sentence + " "):
        if letter == " ":
            suffix += "a"
            rotate = sentence[start] not in "aeiouAEIOU"
            pieces.append(sentence[start + rotate:end] + sentence[start:start + rotate] + suffix)
            start = end + 1
    return " ".join(pieces)''',
  wrong=[(("word[0].lower()", "word[0]"), "misread")],
  hints=["Which part of a word depends on its position?", "Separate the initial-letter rule from the growing suffix.", "Rotate the first letter only for a consonant. Append ma, then as many extra a letters as the one-based position."],
  shown=singles("Oak Drum", "yak"), whys=["Oak keeps its O. Drum becomes rumD before its suffix is added.", "Moving y to the end gives aky before the suffix."],
  more=lambda: singles("A","y","Ink","dry SKY","one Eel","a b c","U O I E A","Glow at Noon","Tea leaf bell","a "*74+"Z"),
  limits=["1 to 150 characters. Words consist of English letters with exactly one space between words and no surrounding spaces."], time="O(output length)", space="O(output length)")

E(id="shelf-display-trios", title="Shelf Display Trios", topic="arrays", method="one-pass",
  level="medium", leetcode="count-number-of-teams",
  statement="A shop keeps vases of distinct `heights` in shelf order. Choose any three positions i < j < k, keeping that order. Count each triple once if its heights strictly increase or strictly decrease. Vases need not be adjacent and may appear in many triples. Return zero if no triple qualifies.",
  solution='''
def shelf_display_trios(heights):
    total = 0
    for middle, height in enumerate(heights):
        shorter_left = sum(heights[i] < height for i in range(middle))
        shorter_right = sum(heights[i] < height for i in range(middle + 1, len(heights)))
        taller_left = middle - shorter_left
        taller_right = len(heights) - middle - 1 - shorter_right
        # Each left choice pairs with every compatible right choice.
        total += shorter_left * taller_right + taller_left * shorter_right
    return total''', second='''
def shelf_display_trios(heights):
    count = 0
    for i in range(len(heights)):
        for j in range(i + 1, len(heights)):
            for k in range(j + 1, len(heights)):
                if heights[i] < heights[j] < heights[k] or heights[i] > heights[j] > heights[k]:
                    count += 1
    return count''',
  wrong=[((" + taller_left * shorter_right", ""), "misread")],
  hints=["How many times does a triple have a particular middle vase?", "Fix the middle position and count each side separately.", "For a rising triple pair a shorter left vase with a taller right vase. For a falling triple reverse those roles and add both counts."],
  shown=singles([12,5,7,9], [16,12,4,1]), whys=["Only 5, 7, 9 qualifies.", "Every choice of three positions decreases, giving four triples."],
  more=lambda: singles([3,1,2],[1,8,3],[8,6,1],[2,7,12],[7,1,9,3],[1,9,2,8,3],[11,2,4,10,7,8]) + [[random.sample(range(1,100001),n)] for n in (15,41,1000)],
  limits=["3 to 1000 distinct heights from 1 to 100000."], time="O(n²)", space="O(1)")

E(id="stencil-letter-stock", title="Stencil Letter Stock", topic="hashing", method="hash-lookup",
  level="easy", leetcode="maximum-number-of-words-you-can-type",
  statement="A sign maker has a reusable stencil for every lowercase English letter except those listed in `missing`. Given a line of words `text` followed by the string `missing`, return how many word occurrences can be painted in full. Spaces are always available. Count repeated words separately. If no letters are missing, count every word.",
  solution='''
def stencil_letter_stock(text, missing):
    unavailable = set(missing)
    return sum(unavailable.isdisjoint(word) for word in text.split())''', second='''
def stencil_letter_stock(text, missing):
    count = 0
    usable = True
    for letter in text + " ":
        if letter == " ":
            count += usable
            usable = True
        elif letter in missing:
            usable = False
    return count''',
  wrong=[(("text.split()", "set(text.split())"), "wrong_duplicates")],
  hints=["When does a single letter rule out a whole word?", "Store the missing letters in a set.", "Count a word only when its letters and the missing set have no overlap. Visit each occurrence even if it repeats."],
  shown=[["reed reed clay","y"],["tin cup","tu"]], whys=["Both occurrences of reed can be painted, but clay needs y.", "Tin needs t and cup needs u."],
  more=lambda: [["a",""],["b","b"],["ink","q"],["a a a",""],["a a a","a"],["ax by cz","xyz"],["a ab abc","c"],["wool silk wool","s"],["oak ash","abcdefghijklmnopqrstuvwxyz"],["m "*499+"m","n"]],
  limits=["1 to 10000 characters in text. Nonempty lowercase English words are separated by single spaces with no surrounding spaces.", "0 to 26 distinct lowercase English letters in missing."], time="O(len(text) + len(missing))", space="O(len(text) + len(missing))")

def tile_cases():
    cases = singles([[7]], [[8,2]], [[2],[8]], [[8,1,8]], [[4,9],[9,4]],
                    [[5,2],[1,3]], [[2,8],[7,3],[1,6]], [[7],[4],[2],[6]],
                    [[4,8,5,1,9]], [[6,3,9],[2,5,4],[7,1,8]])
    for rows, cols in ((3,5),(7,2),(9,11)):
        values = random.sample(range(1,100001),rows*cols)
        cases.append([[values[i:i+cols] for i in range(0,len(values),cols)]])
    return cases


E(id="kiln-hot-tile", title="Kiln Hot Tile", topic="binary-search", method="binary-search",
  level="medium", leetcode="find-a-peak-element-ii",
  statement="A rectangular kiln map `heat` has unequal readings on any two tiles that share an edge. Return [row, column], indexed from zero, for a tile hotter than its up, down, left and right neighbors. Treat readings outside the map as -1. To select one peak consistently, start with all columns in an inclusive interval. Take its lower middle column. If that column's maximum is below the next column's maximum, keep the columns strictly to its right. Otherwise keep the interval through the middle column. Repeat until one column remains, then take its topmost maximum. Aim for O(rows × log(columns + 1)) time.",
  solution='''
def kiln_hot_tile(heat):
    def hottest_row(column):
        return max(range(len(heat)), key=lambda row: heat[row][column])
    left, right = 0, len(heat[0]) - 1
    while left < right:
        mid = (left + right) // 2
        if heat[hottest_row(mid)][mid] < heat[hottest_row(mid + 1)][mid + 1]:
            left = mid + 1
        else:
            right = mid
    return [hottest_row(left), left]''', second='''
def kiln_hot_tile(heat):
    # Resolve both halves before choosing their winner.
    tops = [max(column) for column in zip(*heat)]
    def winner(start, end):
        if start == end:
            return start
        split = (start + end) // 2
        a = winner(start, split)
        b = winner(split + 1, end)
        return b if tops[split] < tops[split + 1] else a
    col = winner(0, len(tops) - 1)
    for row, readings in enumerate(heat):
        if readings[col] == tops[col]:
            return [row, col]''',
  wrong=[(("][mid] < heat", "][mid] <= heat"), "wrong_order")],
  hints=["What can column maxima tell you about horizontal neighbors?", "Binary search on the sequence of column maxima.", "Keep the rising side at each split, choosing the left half on equality. The final maximum is at least as large as both neighboring column maxima. Since adjacent tiles differ, its edge neighbors are strictly cooler."],
  shown=singles([[7,2,6],[3,9,4]],[[8,1],[2,8],[8,3]]), whys=["Column maxima are 7, 9 and 6. The 9 is at [1, 1].", "Both columns peak at 8, so choose column 0 and its first 8 in row 0."],
  more=tile_cases, limits=["1 to 500 rows and 1 to 500 columns. Each reading is an integer from 1 to 100000."], time="O(rows × log(columns + 1))", space="O(1)")
