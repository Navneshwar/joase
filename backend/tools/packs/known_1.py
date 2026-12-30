import random

r = random.randint
P = []


def E(**k):
    P.append(k)


def arrays(*items):
    return [[item] for item in items]


def numbers(n, low, high):
    return [r(low, high) for _ in range(n)]


def letters(n, alphabet):
    return ''.join(random.choice(alphabet) for _ in range(n))


E(id="ledger-twins", title="Twins in the Ledger", topic="arrays", method="rewrite-in-place",
  leetcode="apply-operations-to-an-array", level="easy",
  statement="A clerk makes one pass through the nonnegative entries in `ledger`. Visit adjacent pairs from left to right, including overlapping pairs. If the two current entries match, double the left one and set the right one to zero. After the entire pass, move all zeros to the end, preserving the order of the other entries. Return the resulting list.",
  solution='''
def ledger_twins(ledger):
    for i in range(len(ledger) - 1):
        if ledger[i] == ledger[i + 1]:
            ledger[i] *= 2
            ledger[i + 1] = 0
    write = 0
    for amount in ledger:
        if amount:
            ledger[write] = amount
            write += 1
    for i in range(write, len(ledger)):
        ledger[i] = 0
    return ledger''', second='''
def ledger_twins(ledger):
    kept = []
    i = 0
    while i < len(ledger):
        value = ledger[i]
        i += 1
        if value and i < len(ledger) and ledger[i] == value:
            value *= 2
            i += 1
        if value:
            kept.append(value)
    return kept + [0] * (len(ledger) - len(kept))''',
  wrong=[(("range(len(ledger) - 1)", "range(0, len(ledger) - 1, 2)"), "wrong_loop")],
  hints=["When do the zeros move?", "Handle the pair updates before compacting the list.", "Scan once more to write each nonzero value into the next free slot. Fill the remaining slots with zeros."],
  shown=arrays([0,7,7,14], [3,3,3]), whys=["The sevens merge. The resulting 14 stays separate from the last 14.", "Only the first two threes merge."],
  more=lambda: arrays([0,0], [1,0], [0,6], [1000,1000], [4,0,4], [8,8,8,8], *[numbers(n,0,4) for n in (6,9,14,21,56)]),
  limits=["2 <= len(ledger) <= 1000", "0 <= entry <= 1000"], time="O(n)", space="O(1)")

E(id="pantry-varieties", title="Pantry Varieties", topic="greedy", method="sort-then-pick",
  leetcode="least-number-of-unique-integers-after-k-removals", level="medium",
  statement="Each jar in `labels` carries an integer variety code. Give away exactly `k` jars of your choice. Return the smallest number of different codes left on the shelf. An empty shelf has zero varieties.",
  solution='''
def pantry_varieties(labels, k):
    counts = collections.Counter(labels)
    remaining = len(counts)
    for cost in sorted(counts.values()):
        if cost > k:
            break
        k -= cost
        remaining -= 1
    return remaining''', second='''
def pantry_varieties(labels, k):
    counts = collections.Counter(labels)
    # Bucket the varieties by the number of jars needed to erase one.
    buckets = [0] * (len(labels) + 1)
    for cost in counts.values():
        buckets[cost] += 1
    left = len(counts)
    for cost in range(1, len(buckets)):
        erased = min(buckets[cost], k // cost)
        left -= erased
        k -= erased * cost
    return left''',
  wrong=[(("cost > k", "cost >= k"), "off_by_one")],
  hints=["What does it cost to remove one variety completely?", "Count the jars of each variety and sort the counts.", "Buy the cheapest complete removals first. Once the next cost exceeds the remaining budget, giving away the remaining jars cannot erase another variety."],
  shown=[[[6,8,6,9,8,2],3], [[12,12,12],2]], whys=["Give away 9, 2 and one other jar. Both repeated codes still have a jar.", "One jar of variety 12 must stay."],
  more=lambda: [[[1],0], [[1],1], [[9,7,5],2], [[5,5,8,8],2], [[1000000000,1],2]] + [[numbers(n,1,9),n//3] for n in (6,10,17,30,55,89)],
  limits=["1 <= len(labels) <= 100000", "1 <= label <= 1000000000", "0 <= k <= len(labels)"], time="O(n + u log u) for u varieties", space="O(u)")

E(id="kiln-batches", title="Kiln Batches", topic="others", method="simulation",
  leetcode="minimum-pair-removal-to-sort-array-i", level="easy",
  statement="A potter records signed heat adjustments in `batches`. Stop as soon as the entries are nondecreasing (equal neighbors are fine). Until then, find the adjacent pair with the smallest sum, choosing the leftmost pair on a tie. Replace those two entries by their sum in the same spot. Return the number of replacements, or zero if the list is already in order.",
  solution='''
def kiln_batches(batches):
    steps = 0
    while any(a > b for a, b in zip(batches, batches[1:])):
        best = 0
        for i in range(1, len(batches) - 1):
            if batches[i] + batches[i + 1] < batches[best] + batches[best + 1]:
                best = i
        batches[best:best + 2] = [batches[best] + batches[best + 1]]
        steps += 1
    return steps''', second='''
def kiln_batches(batches):
    if batches == sorted(batches):
        return 0
    total, i = min((a + b, i) for i, (a, b) in enumerate(zip(batches, batches[1:])))
    return 1 + kiln_batches(batches[:i] + [total] + batches[i + 2:])''',
  wrong=[(("a > b for", "a < b for"), "misread")],
  hints=["When can you stop before making any replacement?", "Simulate the rule on the current list.", "Track the best pair while scanning from the left. Change your choice only for a strictly smaller sum."],
  shown=arrays([3,-2,3], [4,4,8]), whys=["Both sums are 1. Merging the left pair leaves [1, 3], already in order.", "Equal neighbors are allowed."],
  more=lambda: arrays([0], [-1000,1000], [8,-1], [-2,-3,-4], [0,0,-1], [5,1,4,2], *[numbers(n,-9,9) for n in (7,12,18,26,50)]),
  limits=["1 <= len(batches) <= 50", "-1000 <= adjustment <= 1000"], time="O(n²)", space="O(n)")

E(id="courtyard-patches", title="Courtyard Patches", topic="graphs", method="flood-fill",
  leetcode="number-of-closed-islands", level="medium",
  statement="On the rectangular plan `tiles`, zero marks soil and one marks paving. Soil tiles joined along an edge form a patch. Corner contact does not join patches. Count the soil patches with no tile in the first or last row or column. Return zero if none qualify.",
  solution='''
def courtyard_patches(tiles):
    rows, cols = len(tiles), len(tiles[0])
    answer = 0
    for row in range(rows):
        for col in range(cols):
            if tiles[row][col]:
                continue
            stack = [(row, col)]
            tiles[row][col] = 1
            enclosed = True
            while stack:
                i, j = stack.pop()
                if i in (0, rows - 1) or j in (0, cols - 1):
                    enclosed = False
                for x, y in ((i-1,j), (i+1,j), (i,j-1), (i,j+1)):
                    if 0 <= x < rows and 0 <= y < cols and tiles[x][y] == 0:
                        tiles[x][y] = 1
                        stack.append((x, y))
            answer += enclosed
    return answer''', second='''
def courtyard_patches(tiles):
    rows, cols = len(tiles), len(tiles[0])
    outside = rows * cols
    parent = list(range(outside + 1))
    def root(cell):
        while cell != parent[cell]:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell
    soil = []
    for i, row in enumerate(tiles):
        for j, tile in enumerate(row):
            if tile:
                continue
            cell = i * cols + j
            soil.append(cell)
            if i in (0, rows-1) or j in (0, cols-1):
                parent[root(cell)] = root(outside)
            if i and tiles[i-1][j] == 0:
                parent[root(cell)] = root(cell-cols)
            if j and row[j-1] == 0:
                parent[root(cell)] = root(cell-1)
    return len({root(cell) for cell in soil} - {root(outside)})''',
  wrong=[(("or j in (0, cols - 1)", "and j in (0, cols - 1)"), "misread")],
  hints=["Can you decide whether to count a patch by looking at only its first tile?", "Flood-fill each patch and remember whether it touches the rim.", "Mark soil as soon as you put it on the stack. Finish exploring even after finding a rim tile, so you never count a fragment twice."],
  shown=arrays([[0,1,1],[1,0,1],[1,1,1]], [[1,0,1],[1,0,1],[1,1,1]]), whys=["The center patch touches the corner patch only diagonally.", "The middle soil tile connects directly to the top edge."],
  more=lambda: arrays([[1]], [[0]], [[0,0,1]], [[1],[0]], [[1]*5,[1,0,1,0,1],[1]*5], *[[numbers(n+1,0,1) for _ in range(n)] for n in (3,4,6,8,11,17)]),
  limits=["1 <= rows, columns <= 100", "Every tile is 0 or 1"], time="O(rows × columns)", space="O(rows × columns)")

E(id="ribbon-trimmings", title="Ribbon Trimmings", topic="dynamic-programming", method="interval-dp",
  leetcode="valid-palindrome-iii", level="hard",
  statement="A ribbon carries lowercase letters in `printwork`. You may cut out at most `k` individual letters from any positions. Keep the other letters in order. Return True if the remaining print can read the same forward and backward, including when it already does. Otherwise return False.",
  solution='''
def ribbon_trimmings(printwork, k):
    n = len(printwork)
    cost = [0] * n
    for left in range(n - 2, -1, -1):
        inner = 0
        for right in range(left + 1, n):
            below = cost[right]
            if printwork[left] == printwork[right]:
                cost[right] = inner
            else:
                cost[right] = 1 + min(below, cost[right - 1])
            # The previous row supplies the inner interval for the next pair.
            inner = below
    return cost[-1] <= k''', second='''
def ribbon_trimmings(printwork, k):
    reverse = printwork[::-1]
    lengths = [0] * (len(reverse) + 1)
    for letter in printwork:
        previous = lengths.copy()
        for j, other in enumerate(reverse, 1):
            if letter == other:
                lengths[j] = 1 + previous[j-1]
            else:
                lengths[j] = max(previous[j], lengths[j-1])
    return len(printwork) - lengths[-1] <= k''',
  wrong=[(("cost[-1] <= k", "cost[-1] < k"), "off_by_one")],
  hints=["What can you do when the two end letters differ?", "Find the minimum deletions for each interval.", "Keep matching ends and use the inner cost. For different ends, pay one deletion and take the cheaper of the two shorter intervals."],
  shown=[["lanternl",3], ["tupqt",1]], whys=["Cut a, e and r to leave lntnl, which reads the same in both directions.", "The t's already match. The three distinct letters between them need two cuts to leave a palindrome."],
  more=lambda: [["x",1], ["az",1], ["mossom",1], ["abcd",4], ["abca",1], ["rotors",1], ["aaabbb",2]] + [[letters(n,"abcd"),n//3] for n in (9,17,32,85,620)],
  limits=["1 <= len(printwork) <= 1000", "1 <= k <= len(printwork)", "Only lowercase English letters"], time="O(n²)", space="O(n)")

E(id="awning-lettering", title="Awning Lettering", topic="two-pointers", method="same-direction",
  leetcode="longest-word-in-dictionary-through-deleting", level="medium",
  statement="An awning displays `text`. Pick one name from `names` that you can leave on display by erasing any letters from the awning without rearranging the rest. Return the longest eligible name. Among equal lengths choose the alphabetically earliest name. Return the empty string if no name fits.",
  solution='''
def awning_lettering(text, names):
    best = ""
    for name in names:
        if len(name) < len(best) or (len(name) == len(best) and name >= best):
            continue
        matched = 0
        for letter in text:
            if matched < len(name) and letter == name[matched]:
                matched += 1
        if matched == len(name):
            best = name
    return best''', second='''
def awning_lettering(text, names):
    positions = collections.defaultdict(list)
    for i, letter in enumerate(text):
        positions[letter].append(i)
    for name in sorted(names, key=lambda word: (-len(word), word)):
        last = -1
        for letter in name:
            choices = positions[letter]
            j = bisect.bisect_right(choices, last)
            if j == len(choices):
                break
            last = choices[j]
        else:
            return name
    return ""''',
  wrong=[(("name >= best", "name <= best"), "wrong_order")],
  hints=["Where should you match the first letter to leave the most room?", "Use a forward pointer in each candidate name.", "Take the earliest available match for each letter. Compare every completed name with the current winner by length and then alphabetically."],
  shown=[["marigold",["gold","grid","mild","maid"]], ["woven",["vow","eve"]]], whys=["Gold, mild and maid all fit. Gold comes first alphabetically.", "Vow needs a w after the v, and eve needs a second e."],
  more=lambda: [["a",["b"]], ["x",["x"]], ["bba",["ab","ba","bb"]], ["pearl",["ear","pea"]], ["stone",["tone","stone"]], ["aa",["aaa","a"]]] + [[letters(n,"abc"),[letters(i,"abcd") for i in range(1,n//2+1)]] for n in (6,11,16,29,48)],
  limits=["1 <= len(text), len(names) <= 1000", "1 <= length of each name <= 1000", "Only lowercase English letters"], time="O(number of names × (length of text + maximum name length))", space="O(1)")

E(id="quilt-inserts", title="Quilt Inserts", topic="dynamic-programming", method="interval-dp",
  leetcode="minimum-insertion-steps-to-make-a-string-palindrome", level="hard",
  statement="Each letter of `strip` marks a fabric color. Sew in one square of any lowercase color at any position per step, including either end. Keep all existing squares in their original order. Return the fewest steps needed to make the colors read identically from both directions. A symmetric strip needs zero steps.",
  solution='''
def quilt_inserts(strip):
    n = len(strip)
    cost = [0] * n
    for left in range(n - 2, -1, -1):
        diagonal = 0
        for right in range(left + 1, n):
            old = cost[right]
            if strip[left] == strip[right]:
                cost[right] = diagonal
            else:
                # Add a mate for either end and finish the shorter interval.
                cost[right] = 1 + min(cost[right], cost[right - 1])
            diagonal = old
    return cost[-1]''', second='''
def quilt_inserts(strip):
    reverse = strip[::-1]
    row = [0] * (len(strip) + 1)
    for color in strip:
        previous = row.copy()
        for j, other in enumerate(reverse, 1):
            if color == other:
                row[j] = previous[j - 1] + 1
            else:
                row[j] = max(row[j - 1], previous[j])
    return len(strip) - row[-1]''',
  wrong=[(("1 + min(", "1 + max("), "misread")],
  hints=["Which end squares can share a pair without extra fabric?", "Compute the insertion cost for intervals, shortest first or one left endpoint at a time.", "Matching ends leave just the inside to fix. Otherwise try matching each end with an inserted copy and keep the smaller cost."],
  shown=[["tart"],["linen"]], whys=["Insert an a after the r to make tarat.", "The two n's can surround the e. The l and i each need a mate."],
  more=lambda: [["m"],["pp"],["jk"],["xyyx"],["ababab"],["abcde"],["zqqqq"]] + [[letters(n,"abcde")] for n in (8,15,27,65,500)],
  limits=["1 <= len(strip) <= 500", "Only lowercase English letters"], time="O(n²)", space="O(n)")

E(id="voucher-signs", title="Voucher Signs", topic="greedy", method="sort-then-pick",
  leetcode="maximize-sum-of-array-after-k-negations", level="easy",
  statement="A kiosk lists signed voucher amounts in `amounts`. Each of exactly `k` button presses changes one chosen amount to its negative. You may press the same voucher repeatedly, and pressing a zero still uses a turn. Return the greatest possible final sum.",
  solution='''
def voucher_signs(amounts, k):
    ordered = sorted(amounts)
    for i, amount in enumerate(ordered):
        if amount >= 0 or k == 0:
            break
        ordered[i] = -amount
        k -= 1
    total = sum(ordered)
    if k % 2:
        total -= 2 * min(ordered)
    return total''', second='''
def voucher_signs(amounts, k):
    heap = amounts.copy()
    heapq.heapify(heap)
    for _ in range(k):
        least = heapq.heappop(heap)
        heapq.heappush(heap, -least)
    return sum(heap)''',
  wrong=[(("if k % 2:", "if k:"), "misread")],
  hints=["Which negative voucher gains the most when flipped?", "Use flips on the most negative amounts first.", "Spare pairs of presses cancel out. If one press remains, lose as little as possible by changing the smallest nonnegative amount."],
  shown=[[[7,-6,-2],1], [[5,9],3]], whys=["Flipping -6 gives 7 + 6 - 2 = 11.", "Two presses cancel, and changing 5 to -5 leaves a sum of 4."],
  more=lambda: [[[0],3], [[8],2], [[-9],4], [[-1,-6,-5],2], [[0,-7,4],8], [[100,-100],1]] + [[numbers(n,-20,20),k] for n,k in ((4,9),(7,2),(11,30),(26,13),(48,10000))],
  limits=["1 <= len(amounts), k <= 10000", "-100 <= amount <= 100"], time="O(n log n)", space="O(n)")

E(id="quieter-followers", title="Quieter Followers", topic="two-pointers", method="merge-sorted",
  leetcode="count-of-smaller-numbers-after-self", level="hard",
  statement="A station records sound readings in time order in `levels`. For each reading, count how many later readings are strictly lower. Count repeated lower readings separately. Return one count per reading in the original order, using zero wherever none are lower.",
  solution='''
def quieter_followers(levels):
    counts = [0] * len(levels)
    def sort_indices(start, stop):
        if stop - start == 1:
            return [start]
        mid = (start + stop) // 2
        left = sort_indices(start, mid)
        right = sort_indices(mid, stop)
        merged = []
        j = 0
        for i in left:
            while j < len(right) and levels[right[j]] < levels[i]:
                merged.append(right[j])
                j += 1
            # The first j readings in the right half are all lower.
            counts[i] += j
            merged.append(i)
        merged.extend(right[j:])
        return merged
    sort_indices(0, len(levels))
    return counts''', second='''
def quieter_followers(levels):
    return [sum(other < level for other in levels[i + 1:])
            for i, level in enumerate(levels)]''',
  wrong=[(("levels[right[j]] < levels[i]", "levels[right[j]] <= levels[i]"), "off_by_one")],
  hints=["If two time blocks are sorted by sound level, can you count across them in one pass?", "Merge sorted blocks of original indices.", "While merging, count the right-block values strictly below each left-block value. Add that count to the original position before you merge the next pair of blocks."],
  shown=arrays([4,-3,4,1,1], [-8,-5]), whys=["The first 4 exceeds -3 and both ones. The second 4 exceeds just the two ones.", "The only later reading is higher."],
  more=lambda: arrays([0], [9,9], [3,2,1], [-10000,10000,-10000], [2,1,2,1], *[numbers(n,-6,6) for n in (9,17,35,63,120,22000)]),
  limits=["1 <= len(levels) <= 100000", "-10000 <= reading <= 10000"], time="O(n log n)", space="O(n)")

E(id="postage-run", title="An Unbroken Run of Postage", topic="greedy", method="farthest-reach",
  leetcode="maximum-number-of-consecutive-values-you-can-make", level="medium",
  statement="You have stamps worth the positive integer amounts in `stamps`. For one envelope you may use any subset, using each physical stamp at most once. Zero is possible with no stamps. Return the length of the consecutive run of possible totals starting at zero. Count zero itself and stop at the first missing total.",
  solution='''
def postage_run(stamps):
    missing = 1
    for value in sorted(stamps):
        if value > missing:
            break
        # Add this stamp to every total from zero through missing - 1.
        missing += value
    return missing''', second='''
def postage_run(stamps):
    totals = {0}
    for value in stamps:
        totals.update({total + value for total in totals})
    missing = 1
    while missing in totals:
        missing += 1
    return missing''',
  wrong=[(("value > missing", "value >= missing"), "off_by_one")],
  hints=["If every total below m is possible, which stamp can extend that run?", "Sort stamps and track the smallest uncovered total.", "A stamp no larger than the first missing amount extends the covered interval by its value. If the next stamp is larger, every remaining stamp also overshoots the gap."],
  shown=arrays([4,1,2,9], [6,2,2]), whys=["The first three stamp values can form every total from 0 through 7. Eight is missing.", "No stamp can make one, so only zero counts."],
  more=lambda: arrays([1], [40000], [1,1], [2,1,1], [1,5,1,1], [1,2,4,8,16], *[numbers(n,1,8) for n in (7,11,17,26,41)], [1]*18000),
  limits=["1 <= len(stamps) <= 40000", "1 <= stamp value <= 40000"], time="O(n log n)", space="O(n)")

E(id="cabinet-walk", title="The Cabinet Walk", topic="trees", method="tree-depth-first",
  leetcode="binary-tree-inorder-traversal", level="easy", kinds=["tree"],
  statement="Each compartment of a cabinet has an integer label and may contain a left and a right compartment. Given the binary tree `root`, list its labels in the following order at every compartment. Visit everything on the left, record the compartment's own label, then visit everything on the right. Keep repeated labels and return an empty list for an empty cabinet.",
  solution='''
def cabinet_walk(root):
    labels = []
    stack = []
    node = root
    while node or stack:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        labels.append(node.val)
        node = node.right
    return labels''', second='''
def cabinet_walk(root):
    if root is None:
        return []
    return cabinet_walk(root.left) + [root.val] + cabinet_walk(root.right)''',
  wrong=[(("node = node.right", "node = None"), "misread")],
  hints=["When is a compartment ready to be recorded?", "Use a stack to remember the compartments above the current one.", "Descend left as far as possible. Pop and record the nearest waiting compartment, then repeat from its right child."],
  shown=arrays([7,-2,9,None,4], [8,8]), whys=["Visit -2 and its right child 4, then 7, then 9.", "The left child and its parent both contribute an 8."],
  more=lambda: arrays([], [-100], [5,None,6], [9,3,None,1], [6,None,4,2], [1,2,3,4,None,None,7], *[numbers(n,-100,100) for n in (8,13,21,29,55)]),
  limits=["0 to 100 nodes", "-100 <= label <= 100"], time="O(n)", space="O(h) excluding output, for tree height h")

E(id="meter-countdown", title="Meter Countdown", topic="others", method="simulation",
  leetcode="number-of-steps-to-reduce-a-number-to-zero", level="easy",
  statement="A meter shows the nonnegative integer `reading`. While it is positive, one tick halves it if it is even or subtracts one if it is odd. Return the number of ticks until it first shows zero. A meter that starts at zero takes zero ticks.",
  solution='''
def meter_countdown(reading):
    ticks = 0
    while reading:
        if reading % 2:
            reading -= 1
        else:
            reading //= 2
        ticks += 1
    return ticks''', second='''
def meter_countdown(reading):
    if reading == 0:
        return 0
    bits = bin(reading)[2:]
    return bits.count("1") + len(bits) - 1''',
  wrong=[(("while reading:", "while reading > 1:"), "off_by_one")],
  hints=["Which action does the current reading allow?", "Simulate a single tick at a time.", "Check parity before each tick. Increase the counter for either action and stop immediately when the new reading is zero."],
  shown=[[11],[16]], whys=["The readings after each tick are 10, 5, 4, 2, 1 and 0.", "Four halvings reach 1, then one subtraction reaches 0."],
  more=lambda: [[n] for n in (0,1,2,3,6,15,31,65,101,2048,65535,1000000)],
  limits=["0 <= reading <= 1000000"], time="O(log(reading + 2))", space="O(1)")

E(id="ink-swatch-runs", title="Ink Swatch Runs", topic="sliding-window", method="stretching-window",
  leetcode="number-of-substrings-containing-all-three-characters", level="medium",
  statement="A printer marks a strip `swatches` with ink codes a, b and c. Count contiguous sections containing at least one of each code. Count each pair of start and end positions once, even if another section spells the same text. Return zero if no section contains all three inks.",
  solution='''
def ink_swatch_runs(swatches):
    last = {"a": -1, "b": -1, "c": -1}
    total = 0
    for end, ink in enumerate(swatches):
        last[ink] = end
        # Every start up to the earliest of these three positions works.
        total += 1 + min(last.values())
    return total''', second='''
def ink_swatch_runs(swatches):
    total = 0
    for start in range(len(swatches)):
        inks = set()
        for end in range(start, len(swatches)):
            inks.add(swatches[end])
            if len(inks) == 3:
                total += len(swatches) - end
                break
    return total''',
  wrong=[(("1 + min(last.values())", "1 + max(last.values())"), "misread")],
  hints=["For a fixed right endpoint, which starting positions capture all three inks?", "Track the latest position of each ink.", "The earliest of those three positions is the last valid start. Add the number of starts through that position, including zero."],
  shown=[["ccaba"],["bbbbc"]], whys=["Ending at b gives two starts. Ending at the last a gives the same two starts, for four sections.", "No section includes an a."],
  more=lambda: [["aaa"],["bac"],["bbbca"],["acacac"],["cbacba"],["abbbbbbc"]] + [[letters(n,"abc")] for n in (7,13,22,37,64)] + [["a"*24000+"bc"]],
  limits=["3 <= len(swatches) <= 50000", "Each character is a, b or c"], time="O(n)", space="O(1)")

E(id="lamp-strip-inverse", title="Lamp Strip Inverse", topic="others", method="bit-tricks",
  leetcode="complement-of-base-10-integer", level="easy",
  statement="A lamp strip displays `number` in binary, using exactly the digits needed, with a single dark lamp for zero. Flip every displayed lamp once. Interpret the resulting bits as an unsigned integer and return its decimal value. Only the displayed positions flip.",
  solution='''
def lamp_strip_inverse(number):
    width = max(1, number.bit_length())
    mask = (1 << width) - 1
    return number ^ mask''', second='''
def lamp_strip_inverse(number):
    flipped = 0
    for lamp in bin(number)[2:]:
        flipped = 2 * flipped + (lamp == "0")
    return flipped''',
  wrong=[(("max(1, number.bit_length())", "number.bit_length()"), "missed_empty")],
  hints=["How many lamps does a power of two use?", "Build a mask of ones as wide as the display.", "Shift a one just beyond the display and subtract one. XOR with that mask to toggle every displayed position."],
  shown=[[18],[13]], whys=["10010 flips to 01101, worth 13.", "1101 flips to 0010, worth 2."],
  more=lambda: [[n] for n in (0,1,2,3,7,8,10,31,64,85,1025,999999999)],
  limits=["0 <= number < 1000000000"], time="O(1) for the bounded integer width", space="O(1)")

E(id="bottom-crate-total", title="Bottom Crate Total", topic="trees", method="tree-level-order",
  leetcode="deepest-leaves-sum", level="medium", kinds=["tree"],
  statement="A storage diagram is a nonempty binary tree `root`. Each crate records a positive item count and has up to two child crates. Depth counts the links from the root. Return the sum of the item counts in all leaves at the greatest depth anywhere in the diagram. A lone root counts as a leaf.",
  solution='''
def bottom_crate_total(root):
    level = [root]
    while level:
        total = 0
        children = []
        for crate in level:
            total += crate.val
            if crate.left:
                children.append(crate.left)
            if crate.right:
                children.append(crate.right)
        level = children
    return total''', second='''
def bottom_crate_total(root):
    deepest = -1
    total = 0
    stack = [(root, 0)]
    while stack:
        crate, depth = stack.pop()
        if not crate.left and not crate.right:
            if depth > deepest:
                deepest, total = depth, 0
            if depth == deepest:
                total += crate.val
        if crate.right:
            stack.append((crate.right, depth + 1))
        if crate.left:
            stack.append((crate.left, depth + 1))
    return total''',
  wrong=[(("total = 0\n        children", "total = root.val\n        children"), "wrong_start")],
  hints=["What do all crates in the last occupied level have in common?", "Process one level at a time.", "Reset the sum at the start of each level and collect its children. When there are no children left, the sum just computed belongs to the deepest leaves."],
  shown=arrays([8,6,2,3,None,4,9], [5,None,7,3]), whys=["At depth two the counts are 3, 4 and 9, totaling 16.", "The crate holding 3 is one level below the crate holding 7."],
  more=lambda: arrays([1], [100], [4,2], [9,None,2], [6,4,9,7], [1,5,5], [3,2,8,None,None,None,9], *[numbers(n,1,100) for n in (9,16,26,47,72)]),
  limits=["1 to 10000 nodes", "1 <= count <= 100"], time="O(n)", space="O(w) for maximum level width")
