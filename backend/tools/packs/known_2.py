import random

r = random.randint
P = []


def E(**fields):
    P.append(fields)


def ints(n, low, high):
    return [r(low, high) for _ in range(n)]


E(id="counter-calendar", title="Counter Calendar", topic="dynamic-programming", method="linear-dp",
  level="easy", leetcode="fibonacci-number",
  statement="A window display shows 0 on day 0 and 1 on day 1. Each later day shows the sum of the previous two displays. Return the number shown on day `n`.",
  solution="""
def counter_calendar(n):
    current, following = 0, 1
    for day in range(n):
        current, following = following, current + following
    return current""",
  second="""
def counter_calendar(n):
    if n < 2:
        return n
    return counter_calendar(n - 1) + counter_calendar(n - 2)""",
  wrong=[(("return current", "return following"), "off_by_one")],
  hints=["Which days determine tomorrow's display?", "Keep the two neighboring numbers.", "Start at day zero. Advance the pair once per day."],
  shown=[[7], [9]], whys=["Days 5 and 6 show 5 and 8, so day 7 shows 13.", "The preceding displays are 13 and 21."],
  more=lambda: [[n] for n in (0, 1, 2, 3, 4, 5, 8, 11, 15, 22, 30)],
  limits=["0 <= n <= 30"], time="O(n)", space="O(1)")

E(id="receipt-columns", title="Receipt Columns", topic="others", method="simulation", level="easy", leetcode="add-strings",
  statement="Two receipt counters send their nonnegative totals as decimal strings `left` and `right`. Return their sum in the same format. Only zero itself starts with a zero. Work with individual digits, without big-integer arithmetic or converting either whole string to a number.",
  solution="""
def receipt_columns(left, right):
    i, j = len(left) - 1, len(right) - 1
    digits = []
    carry = 0
    while i >= 0 or j >= 0 or carry:
        total = carry
        if i >= 0:
            total += int(left[i])
            i -= 1
        if j >= 0:
            total += int(right[j])
            j -= 1
        carry, digit = divmod(total, 10)
        digits.append(str(digit))
    return "".join(reversed(digits))""",
  second="""
def receipt_columns(left, right):
    width = max(len(left), len(right))
    result = [0]
    for a, b in zip(left.zfill(width), right.zfill(width)):
        total = int(a) + int(b)
        # Add any carry back into the prefix already written.
        if total >= 10:
            i = len(result) - 1
            while result[i] == 9:
                result[i] = 0
                i -= 1
            result[i] += 1
        result.append(total % 10)
    start = 0 if result[0] else 1
    return "".join(str(digit) for digit in result[start:])""",
  wrong=[((" or carry:", ":"), "off_by_one")],
  hints=["Which column can you settle first?", "Add digits from right to left with a carry.", "Save the units digit of each total. Move its tens digit into the next column and reverse the saved digits at the end."],
  shown=[["708", "46"], ["95", "905"]], whys=["8 plus 6 leaves 4 and carries 1, giving 754.", "The carry crosses into a new thousands column, giving 1000."],
  more=lambda: [["0","0"],["0","84"],["13","0"],["8","9"],["991","8"],["5","7996"],["777","222"],["10000","1"],["90909","909"],["9"*120,"1"],["1","8"*211]],
  limits=["1 <= length of each string <= 10000", "ASCII decimal digits only"], time="O(a + b)", space="O(max(a, b))")

E(id="ramp-readings", title="Ramp Readings", topic="arrays", method="one-pass", level="easy", leetcode="monotonic-array",
  statement="A surveyor logs elevations in `heights` along a path. Return True if they never decrease or never increase. Level stretches are allowed, and a single reading qualifies.",
  solution="""
def ramp_readings(heights):
    rose = fell = False
    for i in range(1, len(heights)):
        rose |= heights[i] > heights[i - 1]
        fell |= heights[i] < heights[i - 1]
        if rose and fell:
            return False
    return True""",
  second="""
def ramp_readings(heights):
    ordered = sorted(heights)
    return heights == ordered or heights == ordered[::-1]""",
  wrong=[(("heights[i] > heights", "heights[i] >= heights"), "misread")],
  hints=["What two observations would rule out both directions?", "Record whether you have seen a rise and a fall.", "Compare neighbors. Equal readings give no information about direction."],
  shown=[[[10,10,4,-6]], [[-7,-2,-3]]], whys=["The path stays level and then falls.", "A rise from -7 to -2 comes before a fall."],
  more=lambda: [[[4]],[[2,2]],[[5,8]],[[8,5]],[[6]*9],[[3,3,4,3]],[[0,-1,-1]],[[2,8,8,12]],[[4,2,4]], [ints(31,-9,9)], [[-100000,100000]]],
  limits=["1 <= len(heights) <= 100000", "-100000 <= each height <= 100000"], time="O(n)", space="O(1)")

E(id="ticket-insertion", title="Ticket Insertion", topic="linked-list", method="rewire-links", level="medium", leetcode="insertion-sort-list",
  statement="Tickets form a singly linked chain starting at `head`. Use insertion sort to arrange the nodes by nondecreasing ticket number. Take each next ticket from the unsorted chain and insert it in its place among the sorted tickets. Keep repeated numbers. Return the new head.",
  solution="""
def ticket_insertion(head):
    dummy = ListNode(0)
    while head:
        following = head.next
        before = dummy
        while before.next and before.next.val < head.val:
            before = before.next
        head.next = before.next
        before.next = head
        head = following
    return dummy.next""",
  second="""
def ticket_insertion(head):
    numbers, nodes = [], []
    while head:
        place = bisect.bisect_right(numbers, head.val)
        numbers.insert(place, head.val)
        nodes.insert(place, head)
        head = head.next
    for i in range(len(nodes) - 1):
        nodes[i].next = nodes[i + 1]
    nodes[-1].next = None
    return nodes[0]""",
  wrong=[(("before.next.val < head.val", "before.next.val > head.val"), "wrong_order")],
  kinds=["list"], nodes_out=True,
  hints=["How can the next ticket become first?", "Use a temporary node before the sorted chain.", "Save the next unsorted node before changing any links. Find the insertion point and splice the current node there."],
  shown=[[[8,-2,8,3]], [[14,5]]], whys=["Both tickets marked 8 follow -2 and 3.", "Ticket 5 moves ahead of ticket 14."],
  more=lambda: [[[6]], [[0,0]], [[-5000,5000]], [[7,6,5,4]], [[4]*8], [[3,9,3,1,3]], *[[ints(n,-25,25)] for n in (7,12,25,48,90)]],
  limits=["1 <= number of nodes <= 5000", "-5000 <= each ticket number <= 5000"], time="O(n^2)", space="O(1)")

E(id="notice-wordcount", title="Notice Wordcount", topic="arrays", method="one-pass", level="easy", leetcode="maximum-number-of-words-found-in-sentences",
  statement="A board holds one or more `notices`. Each contains lowercase English words separated by single spaces, with no spaces at either end. Return the number of words on the wordiest notice. Ties give the same count.",
  solution="""
def notice_wordcount(notices):
    return max(notice.count(" ") + 1 for notice in notices)""",
  second="""
def notice_wordcount(notices):
    return max(len(notice.split()) for notice in notices)""",
  wrong=[(('count(" ") + 1','count(" ")'),"off_by_one")],
  hints=["What separates neighboring words?", "Count the spaces on each notice.", "A notice starts with one word. Each space introduces one more word, so take the largest count plus one."],
  shown=[[["paint wet","please use side door"]],[["open","stop"]]], whys=["The side-door notice contains four words.", "Both notices contain one word."],
  more=lambda: [[["a"]],[["abc def"]],[["a b","c d"]],[["red","a b","yellow"]],[["a b c","q"]], *[[["go now"]*n + [" ".join(["a"]*n)]] for n in (3,5,8,12,30,50)]],
  limits=["1 <= len(notices) <= 100", "1 <= characters per notice <= 100"], time="O(total characters)", space="O(1)")

E(id="neighboring-sizes", title="Neighboring Sizes", topic="hashing", method="counting", level="easy", leetcode="longest-harmonious-subsequence",
  statement="A print shop logs integer trim settings in `sizes`. Keep any subsequence in its original order. Return the greatest number of readings you can keep whose maximum is exactly one above its minimum. Return 0 if no such choice exists.",
  solution="""
def neighboring_sizes(sizes):
    counts = collections.Counter(sizes)
    best = 0
    for size in counts:
        if size + 1 in counts:
            best = max(best, counts[size] + counts[size + 1])
    return best""",
  second="""
def neighboring_sizes(sizes):
    ordered = sorted(sizes)
    left = best = 0
    for right, value in enumerate(ordered):
        while value - ordered[left] > 1:
            left += 1
        if value - ordered[left] == 1:
            best = max(best, right - left + 1)
    return best""",
  wrong=[(("if size + 1 in counts:", "if counts[size]:"),"misread")],
  hints=["How many distinct settings can a valid choice contain?", "Count each setting and look for its neighbor.", "For each pair one apart, keep every occurrence of both. Take the largest combined count."],
  shown=[[[9,4,8,9,8,12]], [[-4,0,-4]]], whys=["Two 8s and two 9s give four readings.", "No two distinct settings differ by one."],
  more=lambda: [[[1]],[[7]*8],[[-2,-1]],[[8,6,4]],[[9,8,7,6]],[[1,2,1,3,3,3]], *[[ints(n,-5,5)] for n in (9,17,32,51)], [list(range(14000))]],
  limits=["1 <= len(sizes) <= 20000", "-1000000000 <= each setting <= 1000000000"], time="O(n) expected", space="O(n)")

E(id="mirror-lettering", title="Mirror Lettering", topic="others", method="text-matching",
  level="hard", leetcode="shortest-palindrome",
  statement="A sign already reads `text`. Add lowercase English letters only at the front until the whole sign reads the same forwards and backwards. Return the resulting string using the fewest added letters. An empty sign stays empty.",
  solution="""
def mirror_lettering(text):
    joined = text + "#" + text[::-1]
    lengths = [0] * len(joined)
    for i in range(1, len(joined)):
        length = lengths[i - 1]
        while length and joined[i] != joined[length]:
            length = lengths[length - 1]
        if joined[i] == joined[length]:
            length += 1
        lengths[i] = length
    # The final match is the longest prefix equal to its own reverse.
    return text[lengths[-1]:][::-1] + text""",
  second="""
def mirror_lettering(text):
    for end in range(len(text), 0, -1):
        prefix = text[:end]
        if prefix == prefix[::-1]:
            return text[end:][::-1] + text
    return text""",
  wrong=[(("text[lengths[-1]:][::-1]", "text[lengths[-1]:]"),"misread")],
  hints=["Which part of the old sign can be the middle of the finished sign?", "Find the longest palindromic prefix.", "Join the text and its reverse with a separator outside the alphabet. The KMP prefix lengths reveal how much of the start matches the end. Prepend the remaining letters in reverse order."],
  shown=[["levelup"], ["oxxo"]], whys=["Keep level in the middle and add pu to get pulevelup.", "The whole sign is already symmetric."],
  more=lambda: [[s] for s in ("","v","qq","qx","civicx","cabacaba","xyzz","xyxyxy","aabaaa","pinecone","zzxyzz","a"+"b"*49999)],
  limits=["0 <= len(text) <= 50000", "Lowercase English letters only"], time="O(n)", space="O(n)")

E(id="crate-dividers", title="Crate Dividers", topic="linked-list", method="rewire-links", level="medium", leetcode="merge-nodes-in-between-zeros",
  statement="In the chain beginning at `head`, a zero marks a divider and a positive number gives the weight of a parcel. The chain starts and ends with a divider, has at least one parcel, and never has adjacent dividers. Return the head of a chain with one node per section, storing that section's total weight in the original order.",
  solution="""
def crate_dividers(head):
    write = head
    node = head.next
    total = 0
    while node:
        if node.val:
            total += node.val
        else:
            write.val = total
            total = 0
            if node.next:
                write.next = node
                write = node
        node = node.next
    write.next = None
    return head""",
  second="""
def crate_dividers(head):
    groups = []
    node = head.next
    weights = []
    while node:
        if node.val == 0:
            groups.append(sum(weights))
            weights = []
        else:
            weights.append(node.val)
        node = node.next
    result = None
    for total in reversed(groups):
        result = ListNode(total, result)
    return result""",
  wrong=[(("total = 0\n            if node.next", "total = total\n            if node.next"),"wrong_start")],
  kinds=["list"], nodes_out=True,
  hints=["When is a section complete?", "Keep a running total until you meet a divider.", "Write each completed sum into an earlier divider node. Link those nodes in order and end the last link there."],
  shown=[[[0,6,2,0,5,0]], [[0,4,4,2,0]]], whys=["The first section weighs 8 and the second weighs 5.", "The three parcels share one section of weight 10."],
  more=lambda: [[[0,1,0]],[[0,1000,0]],[[0,8,0,8,0]],[[0,1,2,0,1,2,0]],[[0,3,0,2,1,0,4,0]], *[[[0]+[v for _ in range(n) for v in ints(r(1,7),1,1000)+[0]]] for n in (4,5,7,12,20,45)]],
  limits=["3 <= number of nodes <= 200000", "0 <= each node value <= 1000"], time="O(n)", space="O(1) auxiliary")

E(id="ribbon-reversals", title="Ribbon Reversals", topic="hashing", method="counting", level="easy", leetcode="make-two-arrays-equal-by-reversing-subarrays",
  statement="A loom's `pattern` and its current `ribbon` are equal-length lists of color numbers. One move reverses any nonempty contiguous section of the ribbon. Return True if zero or more moves can make the ribbon equal the pattern, including every repeated color.",
  solution="""
def ribbon_reversals(pattern, ribbon):
    # Reversing two neighbors lets us make any permutation.
    return collections.Counter(pattern) == collections.Counter(ribbon)""",
  second="""
def ribbon_reversals(pattern, ribbon):
    return sorted(pattern) == sorted(ribbon)""",
  wrong=[(("collections.Counter", "set"),"wrong_duplicates")],
  hints=["What can a move of length two do?", "Adjacent swaps can arrange colors in any order.", "Each move preserves the number of copies of each color. Matching all the counts is sufficient because adjacent swaps can move each needed color into place."],
  shown=[[[8,3,8,1],[1,8,8,3]], [[5,5,2],[2,2,5]]], whys=["Both ribbons have two 8s, one 3 and one 1.", "The ribbon is missing a second 5."],
  more=lambda: [[[1],[1]],[[1],[1000]],[[7,7],[7,7]],[[4,9],[9,4]],[[6,6],[6,5]], *[[a,a[::-1]] for a in [ints(n,1,20) for n in (4,7,19,38)]], *[[ints(n,1,12),ints(n,1,12)] for n in (8,17,55)]],
  limits=["1 <= common length <= 1000", "1 <= each color number <= 1000"], time="O(n) expected", space="O(n)")

E(id="quiet-meter", title="Quiet Meter", topic="arrays", method="one-pass", level="medium", leetcode="number-of-zero-filled-subarrays",
  statement="A meter writes one integer in `readings` per minute. Count nonempty contiguous intervals in which every reading is zero. Count different start or end positions separately. If there are no quiet minutes, return 0.",
  solution="""
def quiet_meter(readings):
    streak = total = 0
    for value in readings:
        if value == 0:
            streak += 1
            # Each suffix of this streak ends a new quiet interval here.
            total += streak
        else:
            streak = 0
    return total""",
  second="""
def quiet_meter(readings):
    total = 0
    for start in range(len(readings)):
        for end in range(start, len(readings)):
            if readings[end] != 0:
                break
            total += 1
    return total""",
  wrong=[(("total += streak", "total += 1"),"misread")],
  hints=["How many quiet intervals end at this minute?", "Track the current run of zeros.", "A run of length four has four possible starting minutes for an interval ending now. Add the current run length after each zero and reset on any other reading."],
  shown=[[[0,0,-4,0,0]], [[8,-3,2]]], whys=["Each pair of zeros contributes two single minutes and one two-minute interval, for six total.", "Every interval contains a nonzero reading."],
  more=lambda: [[[0]],[[8]],[[0,0,0]],[[0,-2,0]],[[-3,0,0]],[[-1000000000,0,1000000000]], *[[ints(n,-1,1)] for n in (6,10,23,42)], [[0]*31000]],
  limits=["1 <= len(readings) <= 100000", "-1000000000 <= each reading <= 1000000000"], time="O(n)", space="O(1)")

E(id="parcel-pairings", title="Parcel Pairings", topic="two-pointers", method="opposite-ends", level="easy", leetcode="count-pairs-whose-sum-is-less-than-target",
  statement="A depot logs signed weight adjustments in `changes`. Return the number of pairs of distinct entries whose sum is strictly below `ceiling`. Count each pair of positions once, even if their values match. Return 0 when none qualify.",
  solution="""
def parcel_pairings(changes, ceiling):
    ordered = sorted(changes)
    left, right = 0, len(ordered) - 1
    pairs = 0
    while left < right:
        if ordered[left] + ordered[right] < ceiling:
            # All partners between these pointers qualify with the left one.
            pairs += right - left
            left += 1
        else:
            right -= 1
    return pairs""",
  second="""
def parcel_pairings(changes, ceiling):
    count = 0
    for j in range(len(changes)):
        for i in range(j):
            if changes[i] + changes[j] < ceiling:
                count += 1
    return count""",
  wrong=[(("< ceiling:", "<= ceiling:"),"off_by_one")],
  hints=["What happens to a sum as its larger partner gets smaller?", "Sort the adjustments and start at opposite ends.", "If the endpoints fit, pair the left endpoint with every entry up to the right one. Otherwise discard the right endpoint."],
  shown=[[[4,-6,2,4],0],[[3,3,3],6]], whys=["Each of the other three entries pairs with -6.", "Every sum equals the ceiling."],
  more=lambda: [[[0],0], [[-3,-3],-5],[[8,8],16], [[-50,50],1], [[2,2,2,2],5], *[[ints(n,-50,50),r(-50,50)] for n in (3,6,10,16,25,40,50)]],
  limits=["1 <= len(changes) <= 50", "-50 <= changes[i], ceiling <= 50"], time="O(n log n)", space="O(n)")

E(id="trio-trays", title="Trio Trays", topic="greedy", method="sort-then-pick", level="medium", leetcode="divide-array-into-arrays-with-max-difference",
  statement="Pack every sample in `sizes` into trays of exactly three. Each tray's largest size minus its smallest must be at most `gap`. Return [] if packing is impossible. For a unique packing, list sizes in ascending order across all trays, filling one tray before the next. Keep repeated samples.",
  solution="""
def trio_trays(sizes, gap):
    ordered = sorted(sizes)
    trays = []
    for i in range(0, len(ordered), 3):
        if ordered[i + 2] - ordered[i] > gap:
            return []
        trays.append(ordered[i:i + 3])
    return trays""",
  second="""
def trio_trays(sizes, gap):
    stock = collections.Counter(sizes)
    tray, result = [], []
    for size in sorted(stock):
        for copy in range(stock[size]):
            if tray and size > tray[0] + gap:
                return []
            tray.append(size)
            if len(tray) == 3:
                result.append(tray)
                tray = []
    return result""",
  wrong=[(("> gap:", ">= gap:"),"off_by_one")],
  hints=["Which partners give the smallest sample the tightest tray?", "Group neighboring values in sorted order.", "The three smallest values form the tightest possible first tray. In a feasible packing, exchanging larger partners for these smaller ones lets the displaced partners fit in the later trays. Repeat on the remaining values."],
  shown=[[[12,3,14,4,13,3],2],[[7,7,11],3]], whys=["The trays [3, 3, 4] and [12, 13, 14] have spreads 1 and 2.", "The only tray has spread 4."],
  more=lambda: [[[1,1,1],1],[[1,2,3],2],[[5,5,6,6,6,15],2],[[1,100000,1],100000],[[2]*12,1], *[[ints(3*n,1,20),r(1,8)] for n in (2,3,5,7,11,22)], [list(range(12000,0,-1)),2]],
  limits=["3 <= len(sizes) <= 100000 and the length is divisible by 3", "1 <= sizes[i], gap <= 100000"], time="O(n log n)", space="O(n)")

E(id="quarter-shelves", title="Quarter Shelves", topic="binary-search", method="binary-search", level="easy", leetcode="element-appearing-more-than-25-in-sorted-array",
  statement="Shelf labels in `labels` are sorted in nondecreasing order. Exactly one label occupies strictly more than a quarter of the positions. Return that label.",
  solution="""
def quarter_shelves(labels):
    n = len(labels)
    # A run longer than a quarter must cover one of these sample positions.
    for index in (n // 4, n // 2, 3 * n // 4):
        label = labels[index]
        first = bisect.bisect_left(labels, label)
        last = first + n // 4
        if last < n and labels[last] == label:
            return label""",
  second="""
def quarter_shelves(labels):
    counts = collections.Counter(labels)
    for label, count in counts.items():
        if 4 * count > len(labels):
            return label""",
  wrong=[(("first + n // 4", "first + max(0, n // 4 - 1)"), "off_by_one")],
  hints=["How far can you step through a sorted shelf without touching the long run?", "Check the labels at the quarter, halfway and three-quarter positions.", "For each candidate, find its first occurrence by binary search. If the same label is still there a quarter-length farther on, its run is long enough."],
  shown=[[[2,4,7,7,7,8,11,12]], [[3,6,9,12,15,18,18,18,18]]],
  whys=["Three of eight labels are 7. Every other label occurs once.", "Four of nine labels are 18."],
  more=lambda: [[[0]],[[100000,100000]],[[4,4,4]],[[0,0,1,2]],[[2,2,4,5,6,8,8,8]],[[1,2,3,3,4,4,4,8]], *[[sorted(list(range(n))+[n//2]*(n//2))] for n in (7,12,17,34,61,99)]],
  limits=["1 <= len(labels) <= 10000", "0 <= each label <= 100000"], time="O(log n)", space="O(1)")

E(id="button-spacing", title="Button Spacing", topic="hashing", method="counting", level="easy", leetcode="count-number-of-pairs-with-absolute-difference-k",
  statement="A tailor records the diameters of individual buttons in `diameters`. Count pairs of positions whose diameters differ by exactly `gap` in absolute value. Count each pair once. Repeated diameters belong to separate buttons. Return 0 if no pair fits.",
  solution="""
def button_spacing(diameters, gap):
    seen = collections.Counter()
    pairs = 0
    for size in diameters:
        pairs += seen[size - gap] + seen[size + gap]
        seen[size] += 1
    return pairs""",
  second="""
def button_spacing(diameters, gap):
    pairs = 0
    for i in range(len(diameters)):
        for j in range(i):
            if abs(diameters[i] - diameters[j]) == gap:
                pairs += 1
    return pairs""",
  wrong=[((" + seen[size + gap]", ""), "misread")],
  hints=["For this button, which earlier diameters would fit?", "Keep a count for every diameter seen.", "Look up the two sizes exactly the gap away. Add their counts before recording the current button."],
  shown=[[[9,5,9,13],4], [[6,8,6],1]], whys=["Each 9 pairs with the 5 and with the 13, giving four pairs.", "The diameters differ by zero or two."],
  more=lambda: [[[1,100],99],[[12,7],5],[[4,4],1],[[3,6,9],3],[[8]*9,7],[[3,7]*6,4], *[[ints(n,1,100),r(1,99)] for n in (7,16,33,70,140,200)]],
  limits=["2 <= len(diameters) <= 200", "1 <= diameter <= 100", "1 <= gap <= 99"], time="O(n) expected", space="O(distinct diameters)")

E(id="ledger-divider", title="Ledger Divider", topic="arrays", method="prefix-sum", level="medium", leetcode="number-of-ways-to-split-array",
  statement="Insert one divider between consecutive amounts in `ledger`. Both sides must contain at least one entry and keep their original order. Count positions where the left sum is greater than or equal to the right sum. Amounts may be negative. Return 0 if no divider qualifies.",
  solution="""
def ledger_divider(ledger):
    total = sum(ledger)
    left = count = 0
    for i in range(len(ledger) - 1):
        left += ledger[i]
        if left >= total - left:
            count += 1
    return count""",
  second="""
def ledger_divider(ledger):
    count = 0
    for cut in range(1, len(ledger)):
        if sum(ledger[:cut]) >= sum(ledger[cut:]):
            count += 1
    return count""",
  wrong=[(("left >= total", "left > total"),"off_by_one"), (("len(ledger) - 1", "len(ledger)"),"off_by_one")],
  hints=["If you know the left sum, how can you recover the right sum?", "Compute the total once.", "Move one entry at a time to the left sum. Compare it with the remaining total and stop before the right side becomes empty."],
  shown=[[[6,-2,5,1]], [[-8,3,2]]], whys=["After the first and third entries the left sums are 6 and 9, at least the right sums of 4 and 1.", "The left sum stays negative while the right sum stays positive."],
  more=lambda: [[[0,0]],[[1,2]],[[3,-7]],[[-5,-5]],[[1,1,1,1]],[[0]*6],[[-10,20,-10,20,-10]], *[[ints(n,-100000,100000)] for n in (8,19,41,83)], [[100000]*10000+[-99999]*2000]],
  limits=["2 <= len(ledger) <= 100000", "-100000 <= each amount <= 100000"], time="O(n)", space="O(1)")

E(id="pottery-budget", title="Pottery Budget", topic="arrays", method="one-pass", level="easy", leetcode="buy-two-chocolates",
  statement="Mugs on a stall have individual `prices`. You have `budget` coins. Choose exactly two distinct mugs at the smallest combined price, even if they have equal prices. If you can afford both, return the coins left. Otherwise buy neither and return the original budget.",
  solution="""
def pottery_budget(prices, budget):
    cheapest = next_cheapest = float("inf")
    for price in prices:
        if price < cheapest:
            cheapest, next_cheapest = price, cheapest
        elif price < next_cheapest:
            next_cheapest = price
    cost = cheapest + next_cheapest
    return budget - cost if cost <= budget else budget""",
  second="""
def pottery_budget(prices, budget):
    ordered = sorted(prices)
    remaining = budget - ordered[0] - ordered[1]
    return remaining if remaining >= 0 else budget""",
  wrong=[(("cost <= budget", "cost < budget"),"off_by_one"), (("elif price < next_cheapest", "elif cheapest < price < next_cheapest"),"wrong_duplicates")],
  hints=["Which two mugs leave the most coins?", "Track the two lowest prices seen so far.", "When a new lowest price appears, the old lowest becomes second. Compare the final two-price total with the budget."],
  shown=[[[7,4,4,10],11], [[9,5,12],13]], whys=["The two 4-coin mugs leave 3 coins.", "The cheapest pair costs 14, so all 13 coins stay in the purse."],
  more=lambda: [[[1,1],1],[[1,1],2],[[100,100],100],[[8,2,4],6],[[3,9,1],8],[[10,7,5,3],20], *[[ints(n,1,100),r(1,100)] for n in (3,6,12,25,50)]],
  limits=["2 <= len(prices) <= 50", "1 <= each price, budget <= 100"], time="O(n)", space="O(1)")

E(id="echo-initial", title="Echo Initial", topic="hashing", method="hash-lookup", level="easy", leetcode="first-letter-to-appear-twice",
  statement="A clerk types lowercase English initials into `log` from left to right. Return the initial whose second appearance comes earliest. At least one initial occurs twice or more.",
  solution="""
def echo_initial(log):
    seen = set()
    for initial in log:
        if initial in seen:
            return initial
        seen.add(initial)""",
  second="""
def echo_initial(log):
    earliest = len(log)
    for initial in set(log):
        first = log.index(initial)
        second = log.find(initial, first + 1)
        if second != -1:
            earliest = min(earliest, second)
    return log[earliest]""",
  wrong=[(("""
def echo_initial(log):
    for initial in log:
        if log.count(initial) >= 2:
            return initial"""),"wrong_order")],
  hints=["What tells the clerk that the current initial has appeared before?", "Keep a set of initials seen so far.", "Read the log in order. The first time a lookup succeeds, that occurrence finishes the earliest pair."],
  shown=[["mpepmm"], ["quill"]], whys=["The second p occurs before the second m.", "The two final letters are both l."],
  more=lambda: [[s] for s in ("zz","wwx","xyx","abccba","dcdcdc","yxxxy","vowelv","flowerf","abcdefghijj","abcdefghijklmnopqrstuvwxyza","k"*100)],
  limits=["2 <= len(log) <= 100", "Only lowercase English letters; at least one repeats"], time="O(n)", space="O(1)")
