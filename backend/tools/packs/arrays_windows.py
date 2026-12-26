"""Original problems for arrays, hashing, two pointers and sliding window."""
import random
r = random.randint
P = []
def E(id, title, topic, method, level, slug, statement, solution, second, wrong, hints, shown, whys, more, limits, time, space, **k):
    P.append(dict(id=id, title=title, topic=topic, method=method, level=level, leetcode=slug, statement=statement, solution=solution, second=second,
                  wrong=wrong, hints=hints, shown=shown, whys=whys, more=more, limits=limits, time=time, space=space, **k))
def ints(n, a, b): return [r(a, b) for _ in range(n)]
def word(n, letters="abc"): return "".join(random.choice(letters) for _ in range(n))
def grid(h, w, a, b): return [ints(w, a, b) for _ in range(h)]
def spans(n, top):
    """Sorted bookings that do not touch."""
    marks = sorted(random.sample(range(top), 2 * n))
    return [[marks[2 * i], marks[2 * i + 1]] for i in range(n)]
SIZES = (1, 2, 3, 5, 8, 13, 30, 80)

# Arrays
E("odometer-click", "Odometer Click", "arrays", "one-pass", "easy", "plus-one",
  "An old odometer shows a number as a list of `digits`, the first digit on the left. The car drives one more kilometre. Return the new digits. The display may grow by one digit, and it never starts with 0 unless the number is 0.",
  '''
def odometer_click(digits):
    digits = digits[:]
    for i in range(len(digits) - 1, -1, -1):
        if digits[i] < 9:
            digits[i] += 1
            return digits
        # A 9 turns to 0 and the next wheel on the left moves.
        digits[i] = 0
    return [1] + digits''', '''
def odometer_click(digits):
    return [int(c) for c in str(int("".join(map(str, digits))) + 1)]''',
  [(("return [1] + digits", "return digits"), "missed_empty")],
  ["What happens to 1 9 9 when one is added?", "Work from the last digit to the left, like adding on paper.", "Go from right to left. A digit below 9 grows by one and you are done. A 9 becomes 0 and you go on. If every digit was 9, put a 1 in front."],
  [[[1, 2, 9]], [[9, 9]]], ["129 becomes 130.", "99 becomes 100, one digit more."],
  lambda: [[[0]], [[9]], [[1, 0]], [[8, 9, 9, 9]], [[9] * 30]] + [[[r(1, 9)] + ints(n, 0, 9)] for n in (2, 4, 9, 40, 1000)] + [[[5] + [9] * 3000]],
  ["1 <= len(digits) <= 3001", "0 <= digits[i] <= 9"], "O(n)", "O(n)")

E("pyramid-of-sums", "Pyramid of Sums", "arrays", "matrix-walk", "easy", "pascals-triangle",
  "A mason builds a pyramid of numbered stones. Row 1 has a single stone marked 1. Every row after that starts and ends with 1, and each stone between them shows the sum of the two stones it rests against in the row above: the one just left and the one just right of it. Return the first `rows` rows as a list of lists.",
  '''
def pyramid_of_sums(rows):
    pyramid = [[1]]
    while len(pyramid) < rows:
        above = pyramid[-1]
        middle = [above[i] + above[i + 1] for i in range(len(above) - 1)]
        pyramid.append([1] + middle + [1])
    return pyramid''', '''
def pyramid_of_sums(rows):
    import math
    return [[math.comb(r, c) for c in range(r + 1)] for r in range(rows)]''',
  [(("while len(pyramid) < rows:", "while len(pyramid) <= rows:"), "off_by_one")],
  ["Write rows 3 and 4 by hand. Which stones did you look at for each new one?", "Each row needs only the row above it.", "Start with [[1]]. To make the next row, add each pair of neighbours in the last row and put a 1 at both ends."],
  [[4], [1]], ["Row 4 is 1, 1+2, 2+1, 1.", ""], lambda: [[n] for n in (2, 3, 5, 6, 7, 9, 12, 20, 33)], ["1 <= rows <= 33"], "O(rows²)", "O(rows²)")

E("conveyor-turn", "Conveyor Turn", "arrays", "rewrite-in-place", "medium", "rotate-array",
  "Boxes stand on a round conveyor belt, listed in `boxes`. The belt moves `k` places to the right, and a box that leaves the end comes back at the start. Change `boxes` itself so that it shows the new order. `k` can be larger than the number of boxes.",
  '''
def conveyor_turn(boxes, k):
    k %= len(boxes)

    def flip(left, right):
        while left < right:
            boxes[left], boxes[right] = boxes[right], boxes[left]
            left += 1
            right -= 1

    # Flip everything, then put both parts back the right way round.
    flip(0, len(boxes) - 1)
    flip(0, k - 1)
    flip(k, len(boxes) - 1)''', '''
def conveyor_turn(boxes, k):
    old = list(boxes)
    for i, box in enumerate(old):
        boxes[(i + k) % len(old)] = box''',
  [(("k %= len(boxes)", "k = min(k, len(boxes))"), "misread"), ('''
def conveyor_turn(boxes, k):
    k %= len(boxes)
    boxes = boxes[-k:] + boxes[:-k]''', "wrong_return")],
  ["Where does the first box stand after the move?", "Moving by the full length changes nothing, so only the remainder matters.", "Take k modulo the length. Reverse the whole list, then reverse the first k boxes and the rest separately. No second list is needed."],
  [[[1, 2, 3, 4, 5], 2], [[7, 8], 3]], ["4 and 5 leave the end and come back in front.", "Three moves with two boxes are the same as one."],
  lambda: [[[5], 9], [[1, 2, 3], 0], [[1, 2, 3], 3]] + [[ints(n, -9, 99), r(0, 3 * n)] for n in (2, 4, 6, 9, 20, 77)] + [[ints(20000, 0, 999), 12345]],
  ["1 <= len(boxes) <= 20000", "0 <= k"], "O(n)", "O(1)", compare="mutated_first_arg")

E("one-more-booking", "One More Booking", "arrays", "intervals", "medium", "insert-interval",
  "A meeting room has a list of `bookings`, each `[start, end]`. They are sorted by start and do not touch each other. Someone asks for one `extra` booking. Add it and return the new sorted list. If bookings overlap or touch (one ends exactly when the other starts), join them into one.",
  '''
def one_more_booking(bookings, extra):
    start, end = extra
    before, after = [], []
    for a, b in bookings:
        if b < start:
            before.append([a, b])
        elif a > end:
            after.append([a, b])
        else:
            # It touches the new one, so both become one longer booking.
            start, end = min(start, a), max(end, b)
    return before + [[start, end]] + after''', '''
def one_more_booking(bookings, extra):
    out = []
    for a, b in sorted(bookings + [extra]):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out''',
  [(("if b < start:", "if b <= start:"), "off_by_one"), (("max(end, b)", "b"), "misread")],
  ["Which bookings are not changed at all by the new one?", "Split the list into three parts: fully before, touching, fully after.", "Copy what ends before the new start. Let everything that touches stretch the new booking. Then add the rest."],
  [[[[1, 3], [6, 9]], [2, 5]], [[[1, 2], [4, 6]], [6, 8]]], ["[1, 3] and [2, 5] overlap and become [1, 5].", "[4, 6] ends when the new one starts, so they are joined."],
  lambda: [[[], [4, 5]], [[[3, 5]], [1, 2]], [[[3, 5]], [6, 7]], [[[1, 9]], [3, 4]], [[[2, 3], [5, 6]], [1, 9]]] + [[spans(n, 6 * n + 4), sorted(ints(2, 0, 6 * n))] for n in (3, 5, 9, 20, 60)] + [[spans(9000, 90000), [30000, 50000]]],
  ["0 <= len(bookings) <= 9000", "start <= end"], "O(n)", "O(n)")

E("both-awake", "Both Awake", "arrays", "intervals", "medium", "interval-list-intersections",
  "Two pen friends live far apart. `first` and `second` list the times when each is awake, as `[start, end]` with both ends included. Each list is sorted, and its times do not touch. Return all stretches when both are awake, in order. A stretch may be a single moment, such as `[5, 5]`.",
  '''
def both_awake(first, second):
    i = j = 0
    shared = []
    while i < len(first) and j < len(second):
        start = max(first[i][0], second[j][0])
        end = min(first[i][1], second[j][1])
        if start <= end:
            shared.append([start, end])
        # The one that ends first cannot meet anything later.
        if first[i][1] < second[j][1]:
            i += 1
        else:
            j += 1
    return shared''', '''
def both_awake(first, second):
    return sorted([max(a, c), min(b, d)] for a, b in first for c, d in second if max(a, c) <= min(b, d))''',
  [(("if start <= end:", "if start < end:"), "off_by_one"), (("if first[i][1] < second[j][1]:", "if first[i][0] < second[j][0]:"), "pointer_not_moved")],
  ["When do two stretches of time overlap?", "Keep one finger in each list and compare only those two stretches.", "The overlap goes from the later start to the earlier end, if that is not backwards. Then move the finger whose stretch ends first."],
  [[[[0, 2], [5, 9]], [[1, 6]]], [[[1, 5]], [[5, 8]]]], ["", "They share only the moment 5."],
  lambda: [[[], [[1, 2]]], [[[1, 2]], [[3, 4]]], [[[1, 9]], [[2, 3], [5, 6]]]] + [[spans(n, 5 * n + 3), spans(m, 5 * n + 3)] for n, m in ((2, 3), (4, 4), (7, 5), (12, 20), (40, 60))] + [[spans(6000, 40000), spans(6000, 40000)]],
  ["0 <= len(first), len(second) <= 6000"], "O(n + m)", "O(n + m)")

E("dimmer-switches", "Dimmer Switches", "arrays", "prefix-sum", "medium", "corporate-flight-bookings",
  "A corridor has `n` lamps, numbered 1 to n, all at brightness 0. Each entry `[first, last, change]` in `turns` adds `change` to every lamp from `first` to `last`, both included. Return the brightness of all lamps after every turn.",
  '''
def dimmer_switches(n, turns):
    step = [0] * (n + 1)
    for first, last, change in turns:
        # Note only where a change begins and where it stops.
        step[first - 1] += change
        step[last] -= change
    lamps, now = [], 0
    for change in step[:n]:
        now += change
        lamps.append(now)
    return lamps''', '''
def dimmer_switches(n, turns):
    lamps = [0] * n
    for first, last, change in turns:
        for i in range(first - 1, last):
            lamps[i] += change
    return lamps''',
  [(("step[last] -= change", "step[last - 1] -= change"), "off_by_one")],
  ["If lamps 2 to 5 get 3 brighter, where does the brightness jump when you walk along?", "Write down only the jumps, not every lamp.", "Add the change at the first lamp and subtract it just after the last one. A running total over these jumps gives every lamp."],
  [[5, [[1, 2, 10], [2, 4, 5]]], [2, []]], ["Lamp 2 gets both changes: 15.", ""],
  lambda: [[1, [[1, 1, 4]]], [3, [[1, 3, 2], [3, 3, -5]]]] + [[n, [[*sorted(ints(2, 1, n)), r(-9, 9)] for _ in range(m)]] for n, m in ((4, 3), (6, 6), (10, 9), (20, 30), (60, 50), (100, 5))] + [[20000, [[r(1, 100), r(19000, 20000), r(1, 9)] for _ in range(8000)]]],
  ["1 <= n <= 20000", "0 <= len(turns) <= 8000"], "O(n + turns)", "O(n)")

E("garden-ring", "Garden Ring", "arrays", "kadane", "medium", "maximum-sum-circular-subarray",
  "Flower beds stand in a closed ring. `joy[i]` is how much bed i lifts your mood, and it can be negative. You walk past a run of neighbouring beds: at least one bed, and no bed twice. The run may pass from the last bed to the first. Return the largest total you can get.",
  '''
def garden_ring(joy):
    best = high = joy[0]
    worst = low = joy[0]
    for value in joy[1:]:
        high = max(value, high + value)
        best = max(best, high)
        low = min(value, low + value)
        worst = min(worst, low)
    # All beds are bad: leaving out the worst run would leave nothing.
    if best < 0:
        return best
    return max(best, sum(joy) - worst)''', '''
def garden_ring(joy):
    n, ring = len(joy), joy + joy
    best = max(joy)
    for start in range(n):
        total = 0
        for size in range(1, n + 1):
            total += ring[start + size - 1]
            best = max(best, total)
    return best''',
  [(("    if best < 0:\n        return best\n", ""), "missed_empty"), (("return max(best, sum(joy) - worst)", "return best"), "misread")],
  ["A run that crosses the join leaves out some beds. What do those look like?", "The best run is either an ordinary one, or everything except the worst run.", "Find the largest run and the smallest run in one walk. The answer is the larger of the best run and the total minus the worst run. If every value is negative, take the best single bed."],
  [[[5, -3, 5]], [[-3, -2, -7]]], ["Walk from the last bed to the first: 5 + 5.", "You must pass at least one bed."],
  lambda: [[[4]], [[-1]], [[0, -2]], [[2, 2, -9, 3]]] + [[ints(n, -9, 9)] for n in (3, 5, 8, 12, 40, 90)] + [[ints(20000, -500, 500)]], ["1 <= len(joy) <= 20000"], "O(n)", "O(1)")

E("every-good-sale", "Every Good Sale", "arrays", "one-pass", "medium", "best-time-to-buy-and-sell-stock-ii",
  "`prices` holds the price of a rare stamp for each day. You can own one stamp at a time, and you may buy and sell as often as you like, also on the same day. Return the largest total profit.",
  '''
def every_good_sale(prices):
    profit = 0
    for i in range(1, len(prices)):
        # A long rise is the same as many one-day rises.
        profit += max(0, prices[i] - prices[i - 1])
    return profit''', '''
def every_good_sale(prices):
    free, own = 0, -inf
    for p in prices:
        free, own = max(free, own + p), max(own, free - p)
    return free''',
  [(("profit += max(0, prices[i] - prices[i - 1])", "profit = max(profit, prices[i] - prices[0])"), "misread")],
  ["Prices go 1, 4, 6. Is one sale at 6 better than two sales on the way?", "Look only at two neighbouring days at a time.", "Every rise from one day to the next can be earned, and a fall can always be avoided. Add up all rises."],
  [[[3, 1, 5, 4, 6]], [[5, 4, 1]]], ["Buy at 1, sell at 5, buy at 4, sell at 6.", "The price only falls."],
  lambda: [[[]], [[4]], [[2, 2]], [[1, 2, 3, 4]]] + [[ints(n, 1, 30)] for n in (3, 6, 9, 20, 70)] + [[ints(20000, 1, 9999)]], ["0 <= len(prices) <= 20000"], "O(n)", "O(1)")

E("moss-on-the-wall", "Moss on the Wall", "arrays", "matrix-walk", "medium", "game-of-life",
  "Moss grows on a tiled wall. In `wall`, 1 is a mossy tile and 0 a clean one. Every tile has up to 8 neighbours, diagonals included. Overnight all tiles change at the same moment:\n\n- A mossy tile stays mossy only with 2 or 3 mossy neighbours.\n- A clean tile becomes mossy with exactly 3 mossy neighbours.\n\nReturn the wall in the morning.",
  '''
def moss_on_the_wall(wall):
    height, width = len(wall), len(wall[0])
    morning = []
    for row in range(height):
        line = []
        for col in range(width):
            near = -wall[row][col]
            for i in range(max(0, row - 1), min(height, row + 2)):
                near += sum(wall[i][max(0, col - 1):col + 2])
            line.append(int(near == 3 or (near == 2 and wall[row][col] == 1)))
        morning.append(line)
    return morning''', '''
def moss_on_the_wall(wall):
    count = Counter((r + a, c + b) for r, row in enumerate(wall) for c, v in enumerate(row) if v for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
    return [[1 if count[r, c] == 3 or (v and count[r, c] == 2) else 0 for c, v in enumerate(row)] for r, row in enumerate(wall)]''',
  [(("near = -wall[row][col]", "near = 0"), "wrong_start"), (("line.append(int(near == 3 or (near == 2 and wall[row][col] == 1)))", "wall[row][col] = int(near == 3 or (near == 2 and wall[row][col] == 1))\n            line.append(wall[row][col])"), "changed_while_looping")],
  ["If you change a tile at once, what do its neighbours count?", "Count from the old wall, write to a new one.", "For each tile, add up the 3 by 3 square around it, cut off at the edges, and leave out the tile itself. Apply the two rules and store the result in a new grid."],
  [[[[0, 1, 0], [0, 1, 0], [0, 1, 0]]], [[[1]]]], ["The standing line becomes a lying one.", "A lone tile has no neighbours."],
  lambda: [[[[0]]], [[[1, 1], [1, 1]]], [[[1, 1, 1]]]] + [[grid(h, w, 0, 1)] for h, w in ((2, 3), (3, 3), (4, 5), (1, 9), (9, 1), (12, 12), (90, 90))], ["1 <= rows, columns <= 90"], "O(rows · columns)", "O(rows · columns)")

E("mop-the-floor", "Mop the Floor", "arrays", "matrix-walk", "medium", "diagonal-traverse",
  "A cleaning robot mops a floor of numbered tiles along its diagonals. It starts at the top left tile. The first diagonal is that tile alone. It moves up and to the right along the first diagonal, down and to the left along the next, and keeps switching direction. Return the numbers in the order the robot reads them.",
  '''
def mop_the_floor(floor):
    height, width = len(floor), len(floor[0])
    order = []
    for total in range(height + width - 1):
        # Tiles on one diagonal have the same row + column.
        rows = range(max(0, total - width + 1), min(height, total + 1))
        line = [floor[row][total - row] for row in rows]
        order += line if total % 2 else line[::-1]
    return order''', '''
def mop_the_floor(floor):
    cells = [(r, c) for r in range(len(floor)) for c in range(len(floor[0]))]
    cells.sort(key=lambda x: (x[0] + x[1], x[0] if (x[0] + x[1]) % 2 else -x[0]))
    return [floor[r][c] for r, c in cells]''',
  [(("line if total % 2 else line[::-1]", "line[::-1] if total % 2 else line"), "misread")],
  ["What do row and column add up to along one diagonal?", "Handle one diagonal at a time and turn every second one round.", "For each sum of row and column, collect the tiles on that diagonal from top to bottom. Read the even diagonals backwards."],
  [[[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], [[[1, 2], [3, 4], [5, 6]]]], ["1, then 2 4, then 7 5 3, then 6 8, then 9.", ""],
  lambda: [[[[8]]], [[[1, 2, 3, 4]]], [[[1], [2], [3]]]] + [[grid(h, w, 0, 99)] for h, w in ((2, 2), (2, 5), (5, 3), (4, 4), (7, 9), (120, 130))], ["1 <= rows, columns <= 130"], "O(rows · columns)", "O(rows · columns)")

E("one-of-each-label", "One of Each Label", "arrays", "rewrite-in-place", "easy", "remove-duplicates-from-sorted-array",
  "A sorted list `labels` holds some labels more than once. Change the list itself so that each label stays exactly once, still sorted, and the list has no extra places at the end. Return nothing.",
  '''
def one_of_each_label(labels):
    keep = 0
    for label in labels:
        # Write a label only when it differs from the last one kept.
        if keep == 0 or label != labels[keep - 1]:
            labels[keep] = label
            keep += 1
    del labels[keep:]''', '''
def one_of_each_label(labels):
    labels[:] = sorted(set(labels))''',
  [('''
def one_of_each_label(labels):
    for i, label in enumerate(labels):
        if i and labels[i - 1] == label:
            labels.pop(i)''', "changed_while_looping"), (("    del labels[keep:]", "    del labels[keep + 1:]"), "off_by_one")],
  ["In a sorted list, where are all copies of a label?", "Let one position read every label and another mark where the next one to keep goes.", "Walk through the list. When a label differs from the last kept one, write it at the keep position and move that position on. At the end cut off the rest."],
  [[[1, 1, 2, 4, 4, 4]], [[3]]], ["", ""], lambda: [[[]], [[2, 2, 2]], [[1, 2, 3]]] + [[sorted(ints(n, 0, n // 2 + 1))] for n in (2, 4, 7, 12, 30, 99)] + [[sorted(ints(20000, 0, 3000))]],
  ["0 <= len(labels) <= 20000"], "O(n)", "O(1)", compare="mutated_first_arg")

E("locker-twice", "Locker Used Twice", "arrays", "one-pass", "medium", "find-the-duplicate-number",
  "`keys` lists the locker number on each of n + 1 keys. The lockers are numbered 1 to n. Exactly one locker number appears on two or more keys. Return it. Try to do it without changing the list and without extra lists or sets.",
  '''
def locker_twice(keys):
    # Read each number as a jump: a shared number is where two paths meet.
    slow = fast = 0
    while True:
        slow = keys[slow]
        fast = keys[keys[fast]]
        if slow == fast:
            break
    finder = 0
    while finder != slow:
        finder = keys[finder]
        slow = keys[slow]
    return finder''', '''
def locker_twice(keys):
    seen = set()
    for k in keys:
        if k in seen:
            return k
        seen.add(k)''',
  [('''
def locker_twice(keys):
    return sum(keys) - len(keys) * (len(keys) - 1) // 2''', "misread")],
  ["If you jump from place to place, always to the place written there, why must you end in a loop?", "A number that appears twice is entered from two sides, so it is the start of the loop.", "Send a slow walker one jump and a fast walker two jumps at a time until they meet. Start a new walker at place 0 and move both one jump at a time. They meet at the repeated number."],
  [[[1, 3, 2, 3]], [[2, 2, 2]]], ["", "The number may be there more than twice."],
  lambda: [[[1, 1]], [[1, 2, 1]]] + [[(lambda a: random.sample(a, len(a)))(list(range(1, n + 1)) + [r(1, n)])] for n in (3, 4, 6, 9, 15, 40, 99)] + [[[7] * 50 + [1]], [random.sample(list(range(1, 20001)) + [777], 20001)]],
  ["2 <= len(keys) <= 20001", "1 <= keys[i] <= len(keys) - 1"], "O(n)", "O(1)")

E("missing-runners", "Missing Runners", "arrays", "rewrite-in-place", "easy", "find-all-numbers-disappeared-in-an-array",
  "A race had runners 1 to n, where n is the length of `scans`. The finish line scanned n numbers between 1 and n, but some runners were scanned more than once. Return the numbers that were never scanned, from small to large.",
  '''
def missing_runners(scans):
    marks = scans[:]
    for number in scans:
        # A minus sign at place number - 1 means: this runner was seen.
        marks[number - 1] = -abs(marks[number - 1])
    return [i + 1 for i, mark in enumerate(marks) if mark > 0]''', '''
def missing_runners(scans):
    return sorted(set(range(1, len(scans) + 1)) - set(scans))''',
  [(("[i + 1 for", "[i for"), "off_by_one"), (("-abs(marks[number - 1])", "-marks[number - 1]"), "misread")],
  ["How would you tick off runners on paper?", "The numbers 1 to n fit exactly on the places 0 to n - 1.", "For every scan, mark the place that belongs to that number, for example by making its value negative. The places without a mark are the missing runners."],
  [[[4, 3, 2, 4]], [[1, 2]]], ["Runner 1 was never scanned.", "Nobody is missing."],
  lambda: [[[1]], [[2, 2]], [[1, 1, 1]]] + [[ints(n, 1, n)] for n in (3, 5, 8, 14, 50, 99)] + [[ints(20000, 1, 20000)]], ["1 <= len(scans) <= 20000"], "O(n)", "O(1) besides the answer")

E("three-rising-tides", "Three Rising Tides", "arrays", "one-pass", "medium", "increasing-triplet-subsequence",
  "`tides` lists the height of the sea for each day. Return True if there are three days, in this order but not necessarily next to each other, with strictly rising heights. Otherwise return False.",
  '''
def three_rising_tides(tides):
    low = middle = inf
    for height in tides:
        if height <= low:
            low = height
        elif height <= middle:
            # Some lower day came before this one.
            middle = height
        else:
            return True
    return False''', '''
def three_rising_tides(tides):
    n = len(tides)
    return any(any(a < tides[j] for a in tides[:j]) and any(b > tides[j] for b in tides[j + 1:]) for j in range(n))''',
  [(("if height <= low:", "if height < low:"), "off_by_one"), ('''
def three_rising_tides(tides):
    return any(a < b < c for a, b, c in zip(tides, tides[1:], tides[2:]))''', "misread")],
  ["You already know a low day and a higher one after it. What are you waiting for?", "Remember two numbers only: the lowest height so far, and the lowest height that has something lower before it.", "Go through the days. Lower the first number when you can, else the second. A height above both completes three rising days."],
  [[[4, 1, 5, 0, 6]], [[3, 2, 1]]], ["1, 5, 6 rise.", ""], lambda: [[[]], [[1, 2]], [[1, 1, 2]], [[1, 1, 1]], [[1, 2, 2]], [[2, 4, 1, 3]], [[5, 1, 5, 2, 7]]] + [[ints(n, 0, n)] for n in (3, 4, 5, 8)] + [[list(range(20000, 0, -1))], [[2, 9] + [1] * 9000 + [5, 6]]],
  ["0 <= len(tides) <= 20000"], "O(n)", "O(1)")

E("bunting-letters", "Bunting Letters", "arrays", "matrix-walk", "medium", "zigzag-conversion",
  "Letters hang on a zigzag line across `rows` rows. The first letter is in the top row, the next ones go down row by row, then up again row by row, and so on. Read the letters row by row, each row from left to right, and return the text you get. With one row the text does not change.",
  '''
def bunting_letters(text, rows):
    if rows == 1:
        return text
    lines = [""] * rows
    row, step = 0, 1
    for letter in text:
        lines[row] += letter
        # Turn round at the top and at the bottom.
        if row == 0:
            step = 1
        elif row == rows - 1:
            step = -1
        row += step
    return "".join(lines)''', '''
def bunting_letters(text, rows):
    if rows == 1:
        return text
    loop = 2 * rows - 2
    place = lambda i: min(i % loop, loop - i % loop)
    return "".join(text[i] for i in sorted(range(len(text)), key=lambda i: (place(i), i)))''',
  [(("    if rows == 1:\n        return text\n", ""), "missed_empty"), (("elif row == rows - 1:", "elif row == rows:"), "off_by_one")],
  ["Follow the rows of the letters for 3 rows: 0, 1, 2, then what?", "You do not need the picture, only one text per row.", "Keep the current row and a direction. Add each letter to its row's text, and turn round at the top and bottom row. Join the rows at the end."],
  [["GARDENING", 3], ["ABCD", 2]], ["The rows are G E G, A D N N, R I.", "A and C are on top, B and D below."],
  lambda: [["", 3], ["A", 1], ["ABC", 1], ["AB", 5]] + [[word(n, "ABCDEFGH"), k] for n, k in ((5, 2), (7, 4), (14, 5), (30, 3), (60, 7), (9000, 11))], ["0 <= len(text) <= 9000", "1 <= rows <= 1000"], "O(n)", "O(n)")

E("clock-tower-numbers", "Clock Tower Numbers", "arrays", "one-pass", "medium", "integer-to-roman",
  "A stone cutter writes `number` in Roman numerals. The symbols are I = 1, V = 5, X = 10, L = 50, C = 100, D = 500 and M = 1000, written from large to small. Six pairs avoid four equal symbols in a row: IV = 4, IX = 9, XL = 40, XC = 90, CD = 400 and CM = 900. Return the numeral as text.",
  '''
def clock_tower_numbers(number):
    symbols = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
               (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    text = ""
    for value, symbol in symbols:
        # Take the largest symbol as often as it fits.
        text += symbol * (number // value)
        number %= value
    return text''', '''
def clock_tower_numbers(number):
    ones = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]
    tens = ["", "X", "XX", "XXX", "XL", "L", "LX", "LXX", "LXXX", "XC"]
    hundreds = ["", "C", "CC", "CCC", "CD", "D", "DC", "DCC", "DCCC", "CM"]
    return "M" * (number // 1000) + hundreds[number // 100 % 10] + tens[number // 10 % 10] + ones[number % 10]''',
  [(('(900, "CM"), ', ""), "misread")],
  ["Which symbol do you write first for 1994?", "Treat the six pairs as symbols of their own.", "List all 13 symbols from large to small. For each one, write it as often as it fits and keep the remainder."],
  [[1987], [44]], ["M, CM, LXXX, VII.", "XL and IV."], lambda: [[n] for n in (1, 3, 4, 9, 58, 90, 400, 944, 1666, 2026, 3999)], ["1 <= number <= 3999"], "O(1)", "O(1)")

E("spiral-staircase", "Spiral Staircase Plan", "arrays", "matrix-walk", "medium", "spiral-matrix-ii",
  "An architect numbers the tiles of an `n` by `n` floor from 1 to n², walking in a spiral: along the top row to the right, down the right side, back along the bottom, up the left side, then inward. Return the floor as a list of rows.",
  '''
def spiral_staircase(n):
    floor = [[0] * n for _ in range(n)]
    row = col = 0
    down, right = 0, 1
    for number in range(1, n * n + 1):
        floor[row][col] = number
        # The next tile is off the floor or already numbered: turn right.
        if floor[(row + down) % n][(col + right) % n]:
            down, right = right, -down
        row += down
        col += right
    return floor''', '''
def spiral_staircase(n):
    out, low = [], n * n + 1
    while low > 1:
        low, out = low - len(out), [list(range(low - len(out), low))] + [list(x) for x in zip(*out[::-1])]
    return out''',
  [(("[[0] * n for _ in range(n)]", "[[0] * n] * n"), "python_slip"), (("down, right = right, -down", "down, right = -right, down"), "misread")],
  ["When exactly do you turn?", "Walk tile by tile and keep a direction.", "Write the number and look one tile ahead. If that tile is outside or already has a number, turn right first. Then step."],
  [[3], [1]], ["The spiral ends with 9 in the middle.", ""], lambda: [[n] for n in (2, 4, 5, 6, 7, 8, 10, 15, 90)], ["1 <= n <= 90"], "O(n²)", "O(n²)")

E("rainfall-map", "Rainfall Map", "arrays", "prefix-sum", "medium", "range-sum-query-2d-immutable",
  "`rain` is a grid that shows how much rain fell on each square of a map. Each question `[top, left, bottom, right]` asks for the total inside that rectangle, all four edges included. Return the answers in the order of `questions`. There can be many questions, so do not add up each rectangle again.",
  '''
def rainfall_map(rain, questions):
    height, width = len(rain), len(rain[0])
    # total[r][c] is all rain above row r and left of column c.
    total = [[0] * (width + 1) for _ in range(height + 1)]
    for r in range(height):
        for c in range(width):
            total[r + 1][c + 1] = rain[r][c] + total[r][c + 1] + total[r + 1][c] - total[r][c]
    return [total[bottom + 1][right + 1] - total[top][right + 1] - total[bottom + 1][left] + total[top][left]
            for top, left, bottom, right in questions]''', '''
def rainfall_map(rain, questions):
    return [sum(sum(row[b:d + 1]) for row in rain[a:c + 1]) for a, b, c, d in questions]''',
  [((" + total[top][left]", ""), "misread"), (("total[bottom + 1][right + 1] - total[top][right + 1]", "total[bottom][right + 1] - total[top][right + 1]"), "off_by_one")],
  ["If you know the total of every rectangle that starts in the top left corner, how do you get any other?", "Take the big corner rectangle and cut away two strips. What did you cut twice?", "Store the total above and left of every point. A rectangle is the big total minus the part above minus the part on the left, plus the corner that was taken away twice."],
  [[[[1, 2], [3, 4]], [[0, 0, 1, 1], [1, 0, 1, 1]]], [[[5]], [[0, 0, 0, 0]]]], ["All four squares hold 10, the lower row 7.", ""],
  lambda: [[g, [[*(lambda a, b: (a[0], b[0], a[1], b[1]))(sorted(ints(2, 0, len(g) - 1)), sorted(ints(2, 0, len(g[0]) - 1)))] for _ in range(q)]] for g, q in ((grid(1, 5, 0, 9), 4), (grid(4, 1, -5, 9), 4), (grid(3, 3, -9, 9), 6), (grid(4, 6, -9, 9), 9), (grid(8, 8, 0, 9), 20), (grid(20, 9, 0, 99), 30), (grid(30, 30, 0, 9), 40))] + [[grid(120, 120, 0, 9), [[r(0, 5), r(0, 5), r(110, 119), r(110, 119)] for _ in range(9000)]]],
  ["1 <= rows, columns <= 120", "0 <= len(questions) <= 9000"], "O(rows · columns + questions)", "O(rows · columns)")

# Hashing
E("ticket-seen-before", "Ticket Seen Before", "hashing", "hash-lookup", "easy", "contains-duplicate",
  "A guard writes down the number of every ticket shown at the door. Return True if any number in `tickets` appears more than once, otherwise False.",
  '''
def ticket_seen_before(tickets):
    seen = set()
    for ticket in tickets:
        if ticket in seen:
            return True
        seen.add(ticket)
    return False''', '''
def ticket_seen_before(tickets):
    s = sorted(tickets)
    return any(a == b for a, b in zip(s, s[1:]))''',
  [('''
def ticket_seen_before(tickets):
    seen = []
    for ticket in tickets:
        if ticket in seen:
            return True
        seen.append(ticket)
    return False''', "too_slow"), ('''
def ticket_seen_before(tickets):
    return any(a == b for a, b in zip(tickets, tickets[1:]))''', "misread")],
  ["What must the guard remember to answer for the next ticket?", "You need a collection that answers 'is it in there?' at once.", "Keep a set of numbers seen so far. If the next one is already in it, return True. Otherwise add it."],
  [[[4, 9, 4]], [[1, 2, 3]]], ["4 was shown twice.", ""], lambda: [[[]], [[7]], [[7, 7]], [[0, -1, 1, 0]]] + [[ints(n, 0, n * n)] for n in (3, 5, 9, 20, 60)] + [[random.sample(range(10**5), 45000)]],
  ["0 <= len(tickets) <= 45000"], "O(n)", "O(n)")

E("mixed-fridge-magnets", "Mixed Fridge Magnets", "hashing", "counting", "easy", "valid-anagram",
  "Two children each took a pile of letter magnets, given as `first` and `second`. Return True if both piles hold exactly the same letters, each the same number of times. The order does not matter.",
  '''
def mixed_fridge_magnets(first, second):
    count = {}
    for letter in first:
        count[letter] = count.get(letter, 0) + 1
    for letter in second:
        if count.get(letter, 0) == 0:
            return False
        count[letter] -= 1
    # Nothing was missing, so equal lengths mean nothing is left over.
    return len(first) == len(second)''', '''
def mixed_fridge_magnets(first, second):
    return sorted(first) == sorted(second)''',
  [('''
def mixed_fridge_magnets(first, second):
    return set(first) == set(second)''', "wrong_structure"), (("return len(first) == len(second)", "return True"), "misread")],
  ["Do the piles 'aab' and 'abb' match?", "Compare how often each letter appears.", "Count the letters of the first pile. Take away one for each letter of the second. If one is missing, or the lengths differ, the piles are not the same."],
  [["listen", "silent"], ["aab", "abb"]], ["", "Same letters, but not the same number of each."],
  lambda: [["", ""], ["a", ""], ["ab", "ba"], ["ab", "abb"], ["abc", "abd"]] + [(lambda w: [w, "".join(random.sample(w, len(w)))])(word(n, "abcdef")) for n in (4, 9, 30, 20000)] + [[word(8, "ab"), word(8, "ab")] for _ in range(3)], ["0 <= len(first), len(second) <= 20000"], "O(n)", "O(1) for a fixed alphabet")

E("secret-dance", "Secret Dance Steps", "hashing", "hash-lookup", "easy", "word-pattern",
  "A dance is written as a `pattern` of letters, such as \"abba\". A teacher calls out `moves`, words separated by single spaces. Return True if the moves follow the pattern: every letter always stands for the same word, and two different letters never stand for the same word. The number of letters and words must match.",
  '''
def secret_dance(pattern, moves):
    words = moves.split()
    if len(words) != len(pattern):
        return False
    word_of, letter_of = {}, {}
    for letter, word in zip(pattern, words):
        # Check the link in both directions.
        if word_of.setdefault(letter, word) != word or letter_of.setdefault(word, letter) != letter:
            return False
    return True''', '''
def secret_dance(pattern, moves):
    words = moves.split()
    return len(words) == len(pattern) and all((a == b) == (u == v) for a, u in zip(pattern, words) for b, v in zip(pattern, words))''',
  [((" or letter_of.setdefault(word, letter) != letter", ""), "misread"), (("    if len(words) != len(pattern):\n        return False\n", ""), "missed_empty")],
  ["With pattern \"ab\", are the moves \"spin spin\" fine?", "Each letter needs its word, and each word needs its letter.", "Keep two dictionaries, letter to word and word to letter. The first time, store the pair. After that, both must still agree."],
  [["abba", "spin hop hop spin"], ["ab", "spin spin"]], ["", "Two letters may not share a word."],
  lambda: [["a", "hop"], ["aa", "hop hop hop"], ["abc", "hop spin"], ["aaaa", "hop hop hop spin"], ["abab", "clap b clap b"]] + [(lambda p, m: [p, " ".join(m[c] for c in p)])(word(n, "abcd"), dict(a="hop", b="spin", c="clap", d=x)) for n, x in ((5, "turn"), (9, "hop"), (12, "turn"), (20, "clap"), (4000, "turn"))], ["1 <= len(pattern) <= 4000"], "O(n)", "O(n)")

E("poster-from-magazine", "Poster From a Magazine", "hashing", "counting", "easy", "ransom-note",
  "You want to glue a `poster` text from letters cut out of a `magazine`. Each letter in the magazine can be used once. Return True if the magazine has enough letters. All letters are lower case, and there are no spaces.",
  '''
def poster_from_magazine(poster, magazine):
    left = {}
    for letter in magazine:
        left[letter] = left.get(letter, 0) + 1
    for letter in poster:
        if left.get(letter, 0) == 0:
            return False
        left[letter] -= 1
    return True''', '''
def poster_from_magazine(poster, magazine):
    return all(poster.count(c) <= magazine.count(c) for c in set(poster))''',
  [('''
def poster_from_magazine(poster, magazine):
    return all(letter in magazine for letter in poster)''', "misread")],
  ["The poster needs two e's. What do you check?", "Count what you have before you start cutting.", "Count each letter in the magazine. For every letter of the poster take one away. If none is left, the answer is False."],
  [["hello", "halloweenshelf"], ["aa", "ab"]], ["", "There is only one a."],
  lambda: [["", ""], ["", "abc"], ["a", ""], ["a", "b"]] + [[word(n, "abcd"), word(m, "abcd")] for n, m in ((2, 5), (4, 9), (6, 14), (9, 20), (20, 40), (50, 210), (5000, 20000))], ["0 <= len(poster), len(magazine) <= 20000"], "O(n + m)", "O(1) for a fixed alphabet")

E("shared-hobbies", "Shared Hobbies", "hashing", "hash-lookup", "easy", "intersection-of-two-arrays",
  "Two neighbours each list their hobbies as numbers. A number can appear more than once in a list. Return the hobbies that both have, each only once, from small to large.",
  '''
def shared_hobbies(first, second):
    known = set(first)
    shared = set()
    for hobby in second:
        if hobby in known:
            shared.add(hobby)
    return sorted(shared)''', '''
def shared_hobbies(first, second):
    out = []
    for x in sorted(first):
        if x in second and x not in out:
            out.append(x)
    return out''',
  [('''
def shared_hobbies(first, second):
    known = set(first)
    return sorted(hobby for hobby in second if hobby in known)''', "wrong_duplicates")],
  ["How do you avoid listing the same hobby twice?", "Two sets do all the work.", "Put the first list in a set. Walk through the second and collect every value that is in the set, again in a set. Sort at the end."],
  [[[3, 1, 3, 5], [5, 3, 3]], [[1], [2]]], ["", "Nothing in common."],
  lambda: [[[], []], [[1], []], [[2, 2], [2, 2]]] + [[ints(n, 0, m), ints(n, 0, m)] for n, m in ((3, 5), (5, 6), (9, 12), (20, 30), (60, 50), (12000, 20000))] + [[[-1, -5], [-5, 0]]], ["0 <= len(first), len(second) <= 12000"], "O(n log n)", "O(n)")

E("full-egg-cartons", "Full Egg Cartons", "hashing", "hash-lookup", "medium", "continuous-subarray-sum",
  "`eggs[i]` is the number of eggs laid on day i. Return True if there is a run of at least two neighbouring days whose eggs together fill cartons of `size` exactly, with none left over. A total of 0 also counts.",
  '''
def full_egg_cartons(eggs, size):
    # first_day[rest] is the earliest day after which this rest was left.
    first_day = {0: -1}
    rest = 0
    for day, count in enumerate(eggs):
        rest = (rest + count) % size
        if rest not in first_day:
            first_day[rest] = day
        elif day - first_day[rest] >= 2:
            return True
    return False''', '''
def full_egg_cartons(eggs, size):
    for i in range(len(eggs)):
        total = eggs[i]
        for j in range(i + 1, len(eggs)):
            total += eggs[j]
            if total % size == 0:
                return True
    return False''',
  [(("first_day = {0: -1}", "first_day = {}"), "wrong_start"), (("elif day - first_day[rest] >= 2:", "else:"), "misread")],
  ["The eggs up to Monday leave 3 over, and the eggs up to Friday also leave 3. What about the days between?", "Compare the remainders of the running total.", "Two running totals with the same remainder have a multiple of the size between them. Store the first day each remainder appeared and check that at least two days lie between. The empty start has remainder 0."],
  [[[5, 2, 4], 6], [[6, 1], 6]], ["2 + 4 = 6.", "Day 0 alone would fit, but one day is not enough."],
  lambda: [[[6], 6], [[0, 0], 7], [[1, 0], 2], [[2, 4, 3], 6], [[5, 0, 0], 3]] + [[ints(n, 0, 9), k] for n, k in ((3, 7), (4, 11), (5, 23), (8, 40), (9, 97))] + [[[1] * 20000, 20001]], ["1 <= len(eggs) <= 20000", "0 <= eggs[i]", "1 <= size"], "O(n)", "O(min(n, size))")

E("fair-coin-streak", "Fair Coin Streak", "hashing", "hash-lookup", "medium", "contiguous-array",
  "`flips` is a list of coin flips, 1 for heads and 0 for tails. Return the length of the longest run of neighbouring flips with as many heads as tails. Return 0 if there is none.",
  '''
def fair_coin_streak(flips):
    first_place = {0: -1}
    lead = best = 0
    for i, flip in enumerate(flips):
        lead += 1 if flip else -1
        if lead in first_place:
            # The same lead before and after means the run between is fair.
            best = max(best, i - first_place[lead])
        else:
            first_place[lead] = i
    return best''', '''
def fair_coin_streak(flips):
    best = 0
    for i in range(len(flips)):
        heads = 0
        for j in range(i, len(flips)):
            heads += flips[j]
            if 2 * heads == j - i + 1:
                best = max(best, j - i + 1)
    return best''',
  [(("first_place = {0: -1}", "first_place = {}"), "wrong_start"), (("lead += 1 if flip else -1", "lead += flip"), "misread")],
  ["Count +1 for heads and -1 for tails. What is the sum of a fair run?", "Look at the running sum. When does it have the same value twice?", "Between two places with the same running sum, heads and tails are equal. Remember the first place of each sum and measure the distance when it returns."],
  [[[0, 1, 1, 0, 1, 1]], [[1, 1]]], ["The first four flips have two of each.", ""], lambda: [[[]], [[0]], [[0, 1]], [[1, 0, 0]]] + [[ints(n, 0, 1)] for n in (4, 7, 12, 25, 60, 150)] + [[[1] * 9000 + [0] * 8000]], ["0 <= len(flips) <= 20000"], "O(n)", "O(n)")

E("treasure-code-clues", "Treasure Code Clues", "hashing", "counting", "medium", "bulls-and-cows",
  "A chest opens with a `code` of digits. For each `guess` of the same length, the chest shows two numbers: how many digits are right and in the right place, and how many other digits of the guess are in the code but in the wrong place. Each digit of the code can explain only one digit of the guess. Return `[right, misplaced]`.",
  '''
def treasure_code_clues(code, guess):
    right = 0
    in_code, in_guess = Counter(), Counter()
    for a, b in zip(code, guess):
        if a == b:
            right += 1
        else:
            in_code[a] += 1
            in_guess[b] += 1
    # A digit can be matched only as often as both sides have it.
    misplaced = sum(min(in_code[d], in_guess[d]) for d in in_code)
    return [right, misplaced]''', '''
def treasure_code_clues(code, guess):
    right = sum(a == b for a, b in zip(code, guess))
    left = [a for a, b in zip(code, guess) if a != b]
    misplaced = 0
    for a, b in zip(code, guess):
        if a != b and b in left:
            left.remove(b)
            misplaced += 1
    return [right, misplaced]''',
  [('''
def treasure_code_clues(code, guess):
    right = sum(a == b for a, b in zip(code, guess))
    misplaced = sum(a != b and b in code for a, b in zip(code, guess))
    return [right, misplaced]''', "wrong_duplicates")],
  ["The code is 1122 and the guess is 1111. How many are misplaced?", "Take out the exact hits first.", "Count the hits. For all other places count the digits of the code and of the guess separately. For each digit the smaller count is the number of misplaced ones."],
  [["1807", "7810"], ["1122", "1111"]], ["8 is right. 7, 1 and 0 are in the wrong place.", "The other two 1s have no partner."],
  lambda: [["1", "1"], ["1", "2"], ["12", "21"], ["1123", "0111"]] + [[word(n, d), word(n, d)] for n, d in ((3, "123"), (4, "1234"), (6, "123"), (8, "0123456789"), (20, "012"), (9000, "0123456789"))], ["1 <= len(code) = len(guess) <= 9000"], "O(n)", "O(1)")

E("same-tune-other-key", "Same Tune, Other Key", "hashing", "group-by-key", "medium", "group-shifted-strings",
  "Tunes are written with the letters a to z. Shifting a tune moves every letter the same number of steps forward, and z is followed by a. So \"abz\" can become \"bca\". Two tunes are the same if one can be shifted into the other. Return the groups of equal tunes. Keep the tunes in each group, and the groups by their first tune, in the order of `tunes`.",
  '''
def same_tune(tunes):
    groups = {}
    for tune in tunes:
        # The steps between letters do not change when a tune is shifted.
        key = tuple((ord(b) - ord(a)) % 26 for a, b in zip(tune, tune[1:]))
        groups.setdefault((len(tune), key), []).append(tune)
    return list(groups.values())''', '''
def same_tune(tunes):
    def shift(t, k):
        return "".join(chr((ord(c) - 97 + k) % 26 + 97) for c in t)
    out = []
    for t in tunes:
        for g in out:
            if any(shift(g[0], k) == t for k in range(26)):
                g.append(t)
                break
        else:
            out.append([t])
    return out''',
  [(("(ord(b) - ord(a)) % 26", "ord(b) - ord(a)"), "misread")],
  ["What stays the same when all letters move together?", "Look at the distance from each letter to the next.", "Turn each tune into its list of steps, taken modulo 26 because z leads to a. Tunes with the same length and the same steps belong together. Use the steps as a dictionary key."],
  [[["abc", "xyz", "az", "ba", "k"]], [["zab"]]], ["az and ba both go one step back.", ""],
  lambda: [[[]], [["a", "z"]], [["ab", "za", "ac"]]] + [[[word(r(1, 3), "abyz") for _ in range(n)]] for n in (4, 6, 9, 15, 30)] + [[["aa", "bb", "b"]], [[word(4, "abcdefgz") for _ in range(6000)]]], ["0 <= len(tunes) <= 6000"], "O(total letters)", "O(total letters)")

E("four-dice-bags", "Four Dice Bags", "hashing", "hash-lookup", "medium", "4sum-ii",
  "Four bags `a`, `b`, `c` and `d` hold numbered dice. The numbers can be negative. You take one die from each bag. Return in how many ways the four numbers add up to 0. Two dice with the same number still count as different dice.",
  '''
def four_dice_bags(a, b, c, d):
    pairs = Counter(x + y for x in a for y in b)
    # Each pair from c and d needs the opposite sum.
    return sum(pairs[-(x + y)] for x in c for y in d)''', '''
def four_dice_bags(a, b, c, d):
    return sum(w + x + y + z == 0 for w in a for x in b for y in c for z in d)''',
  [(("Counter(x + y for x in a for y in b)", "Counter({x + y for x in a for y in b})"), "wrong_duplicates"), ('''
def four_dice_bags(a, b, c, d):
    count = 0
    last = Counter(d)
    for x in a:
        for y in b:
            for z in c:
                count += last[-(x + y + z)]
    return count''', "too_slow")],
  ["If two dice add up to 5, what must the other two add up to?", "Split four bags into two pairs of bags.", "Count every sum of a die from a and one from b. Then for every sum from c and d, look up how often its opposite was counted."],
  [[[1, 2], [-2, -1], [-1, 2], [0, 2]], [[0], [0], [0], [1]]], ["1 - 2 - 1 + 2 and 2 - 1 - 1 + 0.", ""],
  lambda: [[[0], [0], [0], [0]], [[0, 0], [0, 0], [0, 0], [0, 0]], [[], [1], [1], [1]]] + [[ints(n, -9, 9) for _ in range(4)] for n in (1, 2, 3, 5, 8, 14)] + [[ints(400, -9999, 9999) for _ in range(4)]], ["0 <= size of each bag <= 400"], "O(n²)", "O(n²)")

E("same-number-of-votes", "No Two Tied", "hashing", "counting", "easy", "unique-number-of-occurrences",
  "`votes` lists the number of the candidate on each ballot. Return True if no two candidates received the same number of votes. Candidates without votes do not matter.",
  '''
def no_two_tied(votes):
    count = {}
    for candidate in votes:
        count[candidate] = count.get(candidate, 0) + 1
    totals = list(count.values())
    # A set drops equal totals, so a tie makes it shorter.
    return len(set(totals)) == len(totals)''', '''
def no_two_tied(votes):
    totals = sorted(votes.count(c) for c in set(votes))
    return all(a != b for a, b in zip(totals, totals[1:]))''',
  [(("return len(set(totals)) == len(totals)", "return len(set(totals)) == len(votes)"), "misread")],
  ["What do you need to know about each candidate?", "Count first, then compare the counts.", "Count the votes per candidate. Put the totals in a set. If the set is smaller than the number of candidates, two totals were equal."],
  [[[1, 2, 2, 1, 1, 3]], [[1, 2]]], ["3, 2 and 1 votes.", "One vote each is a tie."], lambda: [[[]], [[5]], [[5, 5]], [[1, 1, 2, 2]]] + [[ints(n, 0, k)] for n, k in ((5, 2), (7, 2), (12, 3), (20, 4), (60, 5), (20000, 150))] + [[[1] * 4 + [2] * 3 + [9] * 6]], ["0 <= len(votes) <= 20000"], "O(n)", "O(n)")

E("matching-weights", "Matching Weights", "hashing", "hash-lookup", "medium", "max-number-of-k-sum-pairs",
  "A gym pairs up weight plates so that each bar carries exactly `target` kilos. Each plate in `plates` can be used once. Return the largest number of pairs.",
  '''
def matching_weights(plates, target):
    waiting = Counter()
    pairs = 0
    for plate in plates:
        if waiting[target - plate] > 0:
            waiting[target - plate] -= 1
            pairs += 1
        else:
            waiting[plate] += 1
    return pairs''', '''
def matching_weights(plates, target):
    s = sorted(plates)
    i, j, pairs = 0, len(s) - 1, 0
    while i < j:
        if s[i] + s[j] == target:
            pairs, i, j = pairs + 1, i + 1, j - 1
        elif s[i] + s[j] < target:
            i += 1
        else:
            j -= 1
    return pairs''',
  [(("            waiting[target - plate] -= 1\n", ""), "wrong_duplicates")],
  ["You hold a plate of 7 and need 10. What are you looking for?", "Let plates without a partner wait, and look them up by weight.", "For each plate check whether the missing weight is waiting. If so, take it away and count a pair. If not, this plate waits."],
  [[[1, 9, 5, 5, 5], 10], [[3, 3], 5]], ["1 with 9, and 5 with 5. One 5 is left.", ""],
  lambda: [[[], 5], [[5], 10], [[5, 5], 10], [[5, 5, 5, 5], 10]] + [[ints(n, 1, 9), 10] for n in (3, 6, 9, 20, 61)] + [[ints(20000, 1, 9999), 10000]], ["0 <= len(plates) <= 20000"], "O(n)", "O(n)")

E("rows-like-columns", "Rows Like Columns", "hashing", "group-by-key", "medium", "equal-row-and-column-pairs",
  "A quilt is an `n` by `n` grid of colour numbers. Count the pairs of one row and one column that hold the same colours in the same order: a row read from left to right, a column from top to bottom. Return that count.",
  '''
def rows_like_columns(quilt):
    rows = Counter(tuple(row) for row in quilt)
    # zip(*quilt) reads the grid column by column.
    return sum(rows[column] for column in zip(*quilt))''', '''
def rows_like_columns(quilt):
    n = len(quilt)
    return sum(all(quilt[r][i] == quilt[i][c] for i in range(n)) for r in range(n) for c in range(n))''',
  [(("Counter(tuple(row) for row in quilt)", "Counter({tuple(row) for row in quilt})"), "wrong_duplicates"), (("sum(rows[column] for column in zip(*quilt))", "sum(rows[tuple(row)] for row in quilt)"), "misread")],
  ["How many comparisons does checking every row with every column take?", "A whole row can be the key of a dictionary.", "Count how often each row appears, as a tuple. Then build each column as a tuple and add up how often it is among the rows."],
  [[[[3, 2, 1], [1, 7, 6], [2, 7, 7]]], [[[1, 1], [1, 1]]]], ["Row 2 (2, 7, 7) equals column 1.", "Both rows match both columns."],
  lambda: [[[[4]]], [[[1, 2], [2, 1]]], [[[1, 2], [3, 4]]]] + [[grid(n, n, 0, 1)] for n in (2, 3, 3, 4, 5, 8)] + [[[[7] * 90] * 90], [grid(110, 110, 0, 1)]], ["1 <= n <= 110"], "O(n²)", "O(n²)")

E("saw-line", "The Saw Line", "hashing", "counting", "medium", "brick-wall",
  "Each row of a wooden `wall` is a list of plank widths. All rows have the same total width. You make one straight cut from top to bottom, not along the outer edges. Where the cut meets a gap between two planks, that row is not damaged. Return the smallest number of planks you have to cut.",
  '''
def saw_line(wall):
    gaps = Counter()
    for row in wall:
        edge = 0
        # The outer edge on the right does not count.
        for plank in row[:-1]:
            edge += plank
            gaps[edge] += 1
    return len(wall) - max(gaps.values(), default=0)''', '''
def saw_line(wall):
    total, best = sum(wall[0]), len(wall)
    for x in range(1, total):
        cut = 0
        for row in wall:
            edge, hit = 0, True
            for plank in row:
                edge += plank
                hit = hit and edge != x
            cut += hit
        best = min(best, cut)
    return best''',
  [(("for plank in row[:-1]:", "for plank in row:"), "off_by_one"), (("max(gaps.values(), default=0)", "max(gaps.values())"), "missed_empty")],
  ["Instead of planks you cut, what could you count?", "The best cut goes through the most gaps.", "For each row add up the widths to get the place of every gap. Count how many rows have a gap at each place. The answer is the number of rows minus the highest count."],
  [[[[1, 2, 2], [3, 2], [1, 4]]], [[[4], [4]]]], ["At width 1 or 3, two rows have a gap, so one plank is cut.", "There are no gaps."],
  lambda: [[[[1, 1]]], [[[5]]]] + [[[(lambda m: [b - a for a, b in zip([0, *m], [*m, w])])(sorted(random.sample(range(1, w), r(0, min(4, w - 1))))) for _ in range(h)]] for h, w in ((2, 4), (3, 6), (4, 8), (6, 10), (9, 12), (20, 25), (40, 9))] + [[[[1] * 60 for _ in range(400)]]], ["1 <= len(wall) <= 400"], "O(number of planks)", "O(width)")

E("longest-mirror-from-letters", "Mirror From Loose Letters", "hashing", "counting", "easy", "longest-palindrome",
  "You have loose `letters` and want to lay the longest word that reads the same forwards and backwards. Upper and lower case are different letters. You do not have to use all of them. Return the length of that word.",
  '''
def mirror_from_letters(letters):
    odd = set()
    for letter in letters:
        # A second copy completes a pair.
        if letter in odd:
            odd.remove(letter)
        else:
            odd.add(letter)
    # One letter without a partner may stand in the middle.
    return len(letters) - max(0, len(odd) - 1)''', '''
def mirror_from_letters(letters):
    pairs = sum(letters.count(c) // 2 * 2 for c in set(letters))
    return pairs + (pairs < len(letters))''',
  [(("len(letters) - max(0, len(odd) - 1)", "len(letters) - len(odd)"), "off_by_one")],
  ["Which letters can stand on both sides?", "Letters come in pairs, except perhaps one.", "Count how many letters have no partner. All pairs can be used, and one single letter may stand in the middle."],
  [["abccccdd"], ["Aa"]], ["For example dccaccd uses 7.", "A and a are different."], lambda: [[""], ["a"], ["bb"], ["ccc"], ["abc"]] + [[word(n, "abAB")] for n in (4, 7, 12, 31)] + [[word(20000, "abcdefghijk")]], ["0 <= len(letters) <= 20000"], "O(n)", "O(1) for a fixed alphabet")

# Two pointers
E("sorted-price-pair", "Sorted Price Pair", "two-pointers", "opposite-ends", "medium", "two-sum-ii-input-array-is-sorted",
  "A shelf of `prices` is sorted from cheap to expensive. You have a voucher worth exactly `target` and want two items that use it up. Return the places of the two items, counted from 1, the smaller one first. There is always exactly one such pair. Use no extra list or dictionary.",
  '''
def sorted_price_pair(prices, target):
    left, right = 0, len(prices) - 1
    while left < right:
        total = prices[left] + prices[right]
        if total == target:
            return [left + 1, right + 1]
        # Too little: only a dearer item on the left can help.
        if total < target:
            left += 1
        else:
            right -= 1''', '''
def sorted_price_pair(prices, target):
    for i in range(len(prices)):
        for j in range(i + 1, len(prices)):
            if prices[i] + prices[j] == target:
                return [i + 1, j + 1]''',
  [(("[left + 1, right + 1]", "[left, right]"), "off_by_one"), ('''
def sorted_price_pair(prices, target):
    for i in range(len(prices)):
        if target - prices[i] in prices:
            return [i + 1, prices.index(target - prices[i]) + 1]''', "misread")],
  ["The cheapest and the dearest item together cost too much. Which one can you rule out?", "Start with one finger at each end.", "If the sum is too small, move the left finger up. If it is too large, move the right finger down. Every move rules out one item for good."],
  [[[2, 5, 8, 11], 13], [[3, 3], 6]], ["2 + 11.", ""],
  lambda: [[[1, 2], 3], [[-3, 0, 4], 1], [[1, 4, 4, 9], 8]] + [(lambda a: [a, a[-1] + a[-2]])(sorted(random.sample(range(-n * 3, n * 9), n))) for n in (3, 6, 15, 50)] + [[[1, 2, 4, 8, 16, 32], t] for t in (5, 18, 40)] + [[list(range(0, 40000, 2)) + [40001, 40003], 80004]],
  ["2 <= len(prices) <= 20002"], "O(n)", "O(1)")

E("closest-trio", "Closest Trio", "two-pointers", "opposite-ends", "medium", "3sum-closest",
  "Three friends stand on a scale together and want to come as close as possible to `target`. `weights` lists the extra weight of everyone in the group, and values can be negative. Return the sum of the three different people whose total is closest to the target. If two sums are equally close, return the smaller one.",
  '''
def closest_trio(weights, target):
    weights = sorted(weights)
    best = sum(weights[:3])
    for i in range(len(weights) - 2):
        left, right = i + 1, len(weights) - 1
        while left < right:
            total = weights[i] + weights[left] + weights[right]
            # Compare the distance first, then the smaller sum.
            if (abs(total - target), total) < (abs(best - target), best):
                best = total
            if total < target:
                left += 1
            else:
                right -= 1
    return best''', '''
def closest_trio(weights, target):
    return min((sum(t) for t in combinations(weights, 3)), key=lambda s: (abs(s - target), s))''',
  [(("best = sum(weights[:3])", "best = 0"), "wrong_start"), (("left, right = i + 1, len(weights) - 1", "left, right = 0, len(weights) - 1"), "misread")],
  ["If one person is fixed, which simpler problem is left?", "Sort first. Then walk inward from both ends for the other two.", "For each first person, put a finger just after them and one at the end. If the total is too small move the left finger, otherwise the right one. Keep the best total seen."],
  [[[-1, 2, 1, -4], 1], [[1, 1, 1], 9]], ["-1 + 2 + 1 = 2 is one away.", ""],
  lambda: [[[0, 0, 0], 1], [[0, 1, 2, 3], 4]] + [[ints(n, -20, 20), r(-30, 30)] for n in (4, 5, 6, 8, 12, 25, 40)] + [[[0, 0, 0, 2], 1], [ints(700, -9999, 9999), 1234567 % 9000]], ["3 <= len(weights) <= 700"], "O(n²)", "O(n)")

E("four-course-menu", "Four Course Menu", "two-pointers", "opposite-ends", "medium", "4sum",
  "Each number in `dishes` says how far a dish is above or below your budget per course. Find all menus of four dishes that add up to exactly `target`. Each dish in the list can be used once, but the list may hold equal numbers. Write each menu from small to large, and do not repeat a menu with the same four numbers. Any order of the menus is fine.",
  '''
def four_course_menu(dishes, target):
    dishes = sorted(dishes)
    size = len(dishes)
    menus = []
    for a in range(size - 3):
        if a > 0 and dishes[a] == dishes[a - 1]:
            continue
        for b in range(a + 1, size - 2):
            if b > a + 1 and dishes[b] == dishes[b - 1]:
                continue
            left, right = b + 1, size - 1
            while left < right:
                total = dishes[a] + dishes[b] + dishes[left] + dishes[right]
                if total < target:
                    left += 1
                elif total > target:
                    right -= 1
                else:
                    menus.append([dishes[a], dishes[b], dishes[left], dishes[right]])
                    left += 1
                    # Skip equal dishes, or the same menu comes again.
                    while left < right and dishes[left] == dishes[left - 1]:
                        left += 1
    return menus''', '''
def four_course_menu(dishes, target):
    return [list(m) for m in {tuple(sorted(c)) for c in combinations(dishes, 4)} if sum(m) == target]''',
  [(("            if b > a + 1 and dishes[b] == dishes[b - 1]:\n                continue\n", ""), "wrong_duplicates"), (("if b > a + 1 and", "if b > 0 and"), "misread")],
  ["You can find two numbers with a given sum in a sorted list. How do you get from two to four?", "Fix two dishes with loops, find the other two from both ends.", "Sort. Choose the first and second dish with two loops and skip values equal to the one just tried. Move two fingers inward for the rest, and skip equal values after every hit."],
  [[[1, 0, -1, 0, -2, 2], 0], [[2, 2, 2, 2, 2], 8]], ["[-2, -1, 1, 2], [-2, 0, 0, 2] and [-1, 0, 0, 1].", "The same menu is listed once."],
  lambda: [[[], 0], [[1, 2, 3], 6], [[1, 2, 3, 4], 10], [[1, 2, 3, 4], 11], [[0] * 9, 0]] + [[ints(n, -6, 6), r(-4, 6)] for n in (5, 6, 8, 11, 16, 24)] + [[ints(110, -500, 500), 7]], ["0 <= len(dishes) <= 110"], "O(n³)", "O(n)", compare="return_unordered")

E("turn-the-beads", "Turn the Beads", "two-pointers", "opposite-ends", "easy", "reverse-string",
  "A string of coloured `beads` is a list of single letters. Turn it round by changing the list itself, so that the last bead comes first. Do not build a second list, and return nothing.",
  '''
def turn_the_beads(beads):
    left, right = 0, len(beads) - 1
    while left < right:
        beads[left], beads[right] = beads[right], beads[left]
        left += 1
        right -= 1''', '''
def turn_the_beads(beads):
    beads[:] = [beads[i] for i in range(len(beads) - 1, -1, -1)]''',
  [('''
def turn_the_beads(beads):
    beads = beads[::-1]''', "wrong_return"), ('''
def turn_the_beads(beads):
    for i in range(len(beads)):
        beads[i], beads[-1 - i] = beads[-1 - i], beads[i]''', "wrong_loop")],
  ["Which bead changes places with the first one?", "Swap pairs from the outside to the inside.", "Put one finger on each end, swap, and move both inward. Stop when they meet. If you went on, you would swap everything back."],
  [[["r", "g", "b"]], [["a", "b", "c", "d"]]], ["", ""], lambda: [[[]], [["x"]], [["x", "y"]]] + [[list(word(n, "rgby"))] for n in (5, 6, 9, 14, 40, 9001)] + [[["a", "a"]]], ["0 <= len(beads) <= 10000"], "O(n)", "O(1)", compare="mutated_first_arg")

E("vowels-swap-seats", "Vowels Swap Seats", "two-pointers", "opposite-ends", "easy", "reverse-vowels-of-a-string",
  "In a row of letters, the vowels a, e, i, o, u (small or capital) turn round: the first vowel trades places with the last one, the second with the second last, and so on. All other characters stay where they are. Return the new text.",
  '''
def vowels_swap_seats(text):
    row = list(text)
    left, right = 0, len(row) - 1
    while left < right:
        if row[left] not in "aeiouAEIOU":
            left += 1
        elif row[right] not in "aeiouAEIOU":
            right -= 1
        else:
            row[left], row[right] = row[right], row[left]
            left += 1
            right -= 1
    return "".join(row)''', '''
def vowels_swap_seats(text):
    vowels = [c for c in text if c.lower() in "aeiou"]
    return "".join(vowels.pop() if c.lower() in "aeiou" else c for c in text)''',
  [(('if row[left] not in "aeiouAEIOU"', 'if row[left] not in "aeiou"'), "misread")],
  ["Which two letters move first in 'orange'?", "Look for the next vowel from both ends.", "Move the left finger until it is on a vowel, then the right one. Swap them, move both on, and repeat until they meet."],
  [["orange"], ["Apple Tree"]], ["o and e change places. The a stays in the middle.", ""], lambda: [[""], ["x"], ["a"], ["ae"], ["bcd"], ["Ae"], ["hello world"]] + [[word(n, "abcdeiOUx ")] for n in (6, 11, 30, 80, 15000)], ["0 <= len(text) <= 15000"], "O(n)", "O(n)")

E("two-choirs", "Two Choirs", "two-pointers", "merge-sorted", "easy", "merge-strings-alternately",
  "Two choirs enter a stage in turns: one singer from `first`, one from `second`, and so on. When one choir is finished, the rest of the other follows. Each singer is a letter. Return the order as one text.",
  '''
def two_choirs(first, second):
    order = []
    for i in range(max(len(first), len(second))):
        if i < len(first):
            order.append(first[i])
        if i < len(second):
            order.append(second[i])
    return "".join(order)''', '''
def two_choirs(first, second):
    if not first:
        return second
    return first[0] + two_choirs(second, first[1:]) if len(first) + len(second) < 900 else "".join(a + b for a, b in zip_longest(first, second, fillvalue=""))''',
  [(("range(max(len(first), len(second)))", "range(min(len(first), len(second)))"), "wrong_loop")],
  ["What happens after the shorter choir is through?", "Use the same place in both texts.", "Go through the places up to the longer length. At each place take the letter of the first text if it has one, then of the second."],
  [["abc", "xyz"], ["ab", "xyzw"]], ["", "z and w follow at the end."], lambda: [["", ""], ["a", ""], ["", "bc"], ["abcd", "x"]] + [[word(n, "abc"), word(m, "xyz")] for n, m in ((2, 3), (5, 5), (9, 4), (30, 50), (100, 99), (9000, 7000))], ["0 <= len(first), len(second) <= 9000"], "O(n + m)", "O(n + m)")

E("sticky-keyboard", "Sticky Keyboard", "two-pointers", "same-direction", "easy", "long-pressed-name",
  "Your keyboard is old: a key may be pressed once and give the same letter several times in a row. You wanted to type `name`, and the screen shows `typed`. Return True if this can happen when you type the name correctly.",
  '''
def sticky_keyboard(name, typed):
    i = 0
    for j in range(len(typed)):
        if i < len(name) and name[i] == typed[j]:
            i += 1
        # An extra letter is fine only if it repeats the one before it.
        elif j == 0 or typed[j] != typed[j - 1]:
            return False
    return i == len(name)''', '''
def sticky_keyboard(name, typed):
    a = [(k, len(list(g))) for k, g in groupby(name)]
    b = [(k, len(list(g))) for k, g in groupby(typed)]
    return len(a) == len(b) and all(x[0] == y[0] and x[1] <= y[1] for x, y in zip(a, b))''',
  [(("return i == len(name)", "return True"), "misread"), ('''
def sticky_keyboard(name, typed):
    i = 0
    for letter in typed:
        if i < len(name) and name[i] == letter:
            i += 1
    return i == len(name)''', "misread")],
  ["The name is 'anna'. Is 'annna' fine? Is 'ana' fine?", "Compare both texts from left to right with a finger in each.", "If the letters match, move both fingers. If not, the typed letter must repeat the one before it. At the end the whole name must be used up."],
  [["alex", "aaleex"], ["anna", "ana"]], ["", "One n is missing."],
  lambda: [["a", "a"], ["a", "b"], ["a", "aab"], ["ab", "a"], ["aa", "aaaa"], ["ab", "aba"]] + [(lambda w: [w, "".join(c * r(1, 3) for c in w)])(word(n, "ab")) for n in (4, 7, 20, 5000)] + [[word(6, "ab"), word(8, "ab")]], ["1 <= len(name), len(typed) <= 15000"], "O(n + m)", "O(1)")

E("three-sticks", "Three Sticks", "two-pointers", "opposite-ends", "medium", "valid-triangle-number",
  "`sticks` lists the lengths of some sticks. Count in how many ways you can pick three sticks that form a triangle: any two of them together must be longer than the third. Sticks of equal length are still different sticks. A stick of length 0 never forms a triangle.",
  '''
def three_sticks(sticks):
    sticks = sorted(sticks)
    count = 0
    for longest in range(len(sticks) - 1, 1, -1):
        left, right = 0, longest - 1
        while left < right:
            if sticks[left] + sticks[right] > sticks[longest]:
                # Every stick from left to right - 1 works with right too.
                count += right - left
                right -= 1
            else:
                left += 1
    return count''', '''
def three_sticks(sticks):
    return sum(a + b > c and a + c > b and b + c > a for a, b, c in combinations(sticks, 3))''',
  [(("> sticks[longest]", ">= sticks[longest]"), "off_by_one"), (("count += right - left", "count += 1"), "misread")],
  ["If the sticks are sorted, which of the three conditions is the only one to check?", "Fix the longest stick and look for pairs from both ends.", "Sort. For each longest stick put fingers on the smallest and the next largest. If they are long enough together, so is every pair with the right finger and something between. Count them all at once."],
  [[[2, 2, 3, 4]], [[1, 2, 3]]], ["2 3 4 twice and 2 2 3 once.", "1 + 2 is not longer than 3."], lambda: [[[]], [[3, 3]], [[3, 3, 3]], [[0, 1, 1]]] + [[ints(n, 0, 12)] for n in (4, 6, 9, 14, 30, 50)] + [[ints(900, 1, 1000)]], ["0 <= len(sticks) <= 900", "0 <= sticks[i]"], "O(n²)", "O(n)")

E("tidy-one-stretch", "Tidy One Stretch", "two-pointers", "same-direction", "medium", "shortest-unsorted-continuous-subarray",
  "`shelf` lists book heights. You may take out one run of neighbouring books, sort just that run and put it back. Return the length of the shortest run that leaves the whole shelf sorted from low to high. Return 0 if the shelf is already sorted.",
  '''
def tidy_one_stretch(shelf):
    start, end = 0, -1
    highest, lowest = -inf, inf
    for i, height in enumerate(shelf):
        if height < highest:
            # A higher book stands before this one, so it must move.
            end = i
        highest = max(highest, height)
    for i in range(len(shelf) - 1, -1, -1):
        if shelf[i] > lowest:
            start = i
        lowest = min(lowest, shelf[i])
    return end - start + 1''', '''
def tidy_one_stretch(shelf):
    s = sorted(shelf)
    off = [i for i in range(len(s)) if s[i] != shelf[i]]
    return off[-1] - off[0] + 1 if off else 0''',
  [(("start, end = 0, -1", "start, end = 0, 0"), "wrong_start"), (("if height < highest:", "if height <= highest:"), "off_by_one")],
  ["Which books are certainly in the wrong place?", "A book must move if a higher one stands before it, or a lower one after it.", "Walk from the left with the highest book so far: the last book below it is the end of the run. Walk from the right with the lowest so far: the last book above it is the start."],
  [[[2, 6, 4, 8, 10, 9, 15]], [[1, 2, 2]]], ["Sort 6 4 8 10 9.", "Already sorted."], lambda: [[[5]], [[2, 1]], [[1, 1]], [[]], [[1, 3, 2, 2, 2]], [[3, 1, 2]]] + [[ints(n, 0, n)] for n in (4, 6, 9, 30)] + [[sorted(ints(9000, 0, 9999)) + [5] + sorted(ints(9000, 10000, 20000))]], ["0 <= len(shelf) <= 20000"], "O(n)", "O(1)")

# Sliding window
E("no-repeated-stickers", "No Repeated Stickers", "sliding-window", "stretching-window", "medium", "longest-substring-without-repeating-characters",
  "Stickers come out of a machine on one long strip, written as the text `strip`. You cut out one piece in which no sticker appears twice. Return the length of the longest such piece.",
  '''
def no_repeated_stickers(strip):
    last = {}
    start = best = 0
    for i, sticker in enumerate(strip):
        # Start after the earlier copy, but never move back.
        if last.get(sticker, -1) >= start:
            start = last[sticker] + 1
        last[sticker] = i
        best = max(best, i - start + 1)
    return best''', '''
def no_repeated_stickers(strip):
    best = 0
    for i in range(len(strip)):
        seen = set()
        for c in strip[i:]:
            if c in seen:
                break
            seen.add(c)
        best = max(best, len(seen))
    return best''',
  [(("if last.get(sticker, -1) >= start:", "if sticker in last:"), "pointer_not_moved"), ('''
def no_repeated_stickers(strip):
    return len(set(strip))''', "misread")],
  ["The piece 'abca' has two a's. Where must a new piece start?", "Keep a window without repeats and move its right end step by step.", "Remember the last place of every sticker. If the next one is already inside the window, move the start just past its earlier copy. The start never moves back."],
  [["abcabcbb"], ["pwwkew"]], ["abc", "wke"], lambda: [[""], ["a"], ["aa"], ["abba"], ["dvdf"], ["tmmzuxt"]] + [[word(n, "abcdef")] for n in (7, 15, 40)] + [[word(20000, "abcdefghijklmnopqrstuvwxyz0123456789")]], ["0 <= len(strip) <= 20000"], "O(n)", "O(alphabet)")

E("all-shuffled-tags", "All Shuffled Tags", "sliding-window", "fixed-window", "medium", "find-all-anagrams-in-a-string",
  "A long ribbon has letters printed on it. Someone looks for every place where the letters of `tag` stand next to each other in any order. Return all start positions in `ribbon`, counted from 0, from left to right.",
  '''
def all_shuffled_tags(ribbon, tag):
    size = len(tag)
    need = Counter(tag)
    window = Counter()
    starts = []
    for i, letter in enumerate(ribbon):
        window[letter] += 1
        if i >= size:
            # The window has a fixed size, so one letter leaves.
            window[ribbon[i - size]] -= 1
        if window == need:
            starts.append(i - size + 1)
    return starts''', '''
def all_shuffled_tags(ribbon, tag):
    want = sorted(tag)
    return [i for i in range(len(ribbon) - len(tag) + 1) if sorted(ribbon[i:i + len(tag)]) == want]''',
  [(("starts.append(i - size + 1)", "starts.append(i - size)"), "off_by_one"), (("if i >= size:", "if i > size:"), "off_by_one")],
  ["What do all shuffles of the tag have in common?", "Compare letter counts, not orders.", "Slide a window as long as the tag. Add the letter that enters, remove the one that leaves, and compare the counts with those of the tag."],
  [["cbaebabacd", "abc"], ["aaaa", "aa"]], ["cba at 0 and bac at 6.", "The places may overlap."], lambda: [["", "a"], ["a", "a"], ["a", "ab"], ["abab", "ab"]] + [[word(n, "abc"), word(m, "abc")] for n, m in ((6, 2), (12, 3), (30, 3), (80, 4), (200, 2))] + [[word(15000, "ab"), word(700, "ab")]], ["0 <= len(ribbon) <= 15000", "1 <= len(tag)"], "O(n)", "O(alphabet)")

E("song-of-vowels", "Song of Vowels", "sliding-window", "fixed-window", "medium", "maximum-number-of-vowels-in-a-substring-of-given-length",
  "A singer picks `k` neighbouring letters of the text `song`. Vowels (a, e, i, o, u) are easy to sing. Return the largest number of vowels in any piece of exactly `k` letters. All letters are lower case.",
  '''
def song_of_vowels(song, k):
    now = sum(letter in "aeiou" for letter in song[:k])
    best = now
    for i in range(k, len(song)):
        now += (song[i] in "aeiou") - (song[i - k] in "aeiou")
        best = max(best, now)
    return best''', '''
def song_of_vowels(song, k):
    return max(sum(c in "aeiou" for c in song[i:i + k]) for i in range(len(song) - k + 1))''',
  [(("best = now\n", "best = 0\n"), "wrong_start"), (("song[i - k]", "song[i - k + 1]"), "off_by_one")],
  ["When the piece moves one letter to the right, which letters change?", "Do not count the whole piece again.", "Count the vowels in the first k letters. For each step add the letter that comes in and subtract the one that goes out. Keep the largest count."],
  [["abciiidef", 3], ["rhythm", 4]], ["iii", "No vowels at all."], lambda: [["a", 1], ["b", 1], ["ab", 2], ["aeb", 1], ["aab", 3]] + [[word(n, "abcde"), k] for n, k in ((7, 3), (12, 5), (30, 30), (60, 7), (20000, 9000))], ["1 <= k <= len(song) <= 20000"], "O(n)", "O(1)")

E("spare-bulbs", "Spare Bulbs", "sliding-window", "stretching-window", "medium", "max-consecutive-ones-iii",
  "A string of lights is a list of 1 (works) and 0 (broken). You have `spare` new bulbs and can replace that many broken ones. Return the length of the longest run of working lights you can get.",
  '''
def spare_bulbs(lights, spare):
    start = broken = best = 0
    for end, light in enumerate(lights):
        broken += light == 0
        # Too many broken lights: give up lights on the left.
        while broken > spare:
            broken -= lights[start] == 0
            start += 1
        best = max(best, end - start + 1)
    return best''', '''
def spare_bulbs(lights, spare):
    best = 0
    for i in range(len(lights)):
        for j in range(i, len(lights)):
            if lights[i:j + 1].count(0) <= spare:
                best = max(best, j - i + 1)
    return best''',
  [(("while broken > spare:", "while broken >= spare:"), "off_by_one"), (("            broken -= lights[start] == 0\n            start += 1", "            broken = 0\n            start = end + 1"), "pointer_not_moved")],
  ["Which runs can be repaired with the bulbs you have?", "You look for the longest run with at most that many zeros.", "Stretch a window to the right and count its zeros. While there are more than you can replace, drop lights on the left. Note the longest window."],
  [[[1, 1, 0, 0, 1, 1, 1, 0, 1], 1], [[0, 0], 0]], ["Replace the 0 before the last light.", ""],
  lambda: [[[], 1], [[0], 0], [[0], 1], [[1, 1], 0], [[0, 0, 0], 5]] + [[ints(n, 0, 1), k] for n, k in ((6, 1), (9, 2), (20, 3), (50, 0), (70, 9), (20000, 4000))], ["0 <= len(lights) <= 20000", "0 <= spare"], "O(n)", "O(1)")

E("two-basket-orchard", "Two Basket Orchard", "sliding-window", "stretching-window", "medium", "fruit-into-baskets",
  "Trees stand in a row, and `trees[i]` is the kind of fruit on tree i. You have two baskets, each for one kind only. Start at any tree and walk to the right, picking exactly one fruit from every tree, until a fruit fits in neither basket. Return the largest number of fruits you can pick.",
  '''
def two_basket_orchard(trees):
    count = Counter()
    start = best = 0
    for end, kind in enumerate(trees):
        count[kind] += 1
        while len(count) > 2:
            left = trees[start]
            count[left] -= 1
            # Remove an empty kind, or len(count) stays too large.
            if count[left] == 0:
                del count[left]
            start += 1
        best = max(best, end - start + 1)
    return best''', '''
def two_basket_orchard(trees):
    best = 0
    for i in range(len(trees)):
        j, kinds = i, set()
        while j < len(trees) and len(kinds | {trees[j]}) <= 2:
            kinds.add(trees[j])
            j += 1
        best = max(best, j - i)
    return best''',
  [(("            if count[left] == 0:\n                del count[left]\n", ""), "wrong_loop"), ('''
def two_basket_orchard(trees):
    return sum(n for _, n in Counter(trees).most_common(2))''', "misread")],
  ["Say it without fruit: which run of numbers are you looking for?", "The longest run with at most two different values.", "Count the kinds inside a window. When a third kind enters, drop trees on the left until one kind is completely gone."],
  [[[1, 2, 1, 3, 3, 1]], [[4, 4, 4]]], ["1 3 3 1", "One basket stays empty."], lambda: [[[]], [[1]], [[1, 2, 3]], [[0, 1, 2, 2]]] + [[ints(n, 0, k)] for n, k in ((5, 2), (9, 2), (20, 3), (70, 2), (100, 5))] + [[ints(9000, 0, 1) + [2] + ints(9000, 0, 1)]], ["0 <= len(trees) <= 20000"], "O(n)", "O(1)")

E("pull-one-card", "Pull One Card", "sliding-window", "stretching-window", "medium", "longest-subarray-of-1s-after-deleting-one-element",
  "`cards` is a row of 0s and 1s. You must take out exactly one card, and the gap closes. Return the length of the longest run of 1s in the new row.",
  '''
def pull_one_card(cards):
    start = zeros = best = 0
    for end, card in enumerate(cards):
        zeros += card == 0
        while zeros > 1:
            zeros -= cards[start] == 0
            start += 1
        # One card of the window is taken out, even if all are 1.
        best = max(best, end - start)
    return best''', '''
def pull_one_card(cards):
    best = 0
    for i in range(len(cards)):
        run = 0
        for c in cards[:i] + cards[i + 1:]:
            run = run + 1 if c else 0
            best = max(best, run)
    return best''',
  [(("best = max(best, end - start)", "best = max(best, end - start + 1)"), "off_by_one"), (("while zeros > 1:", "while zeros > 0:"), "misread")],
  ["Which card is worth pulling out?", "A run of 1s after the pull was a run with at most one 0 before it.", "Slide a window that holds at most one 0. Its length minus one is what is left after pulling a card. That is also right when there is no 0, because you must pull one."],
  [[[1, 1, 0, 1]], [[1, 1, 1]]], ["Pull the 0.", "You must pull a 1."], lambda: [[[0]], [[1]], [[0, 0]], [[0, 1, 0]], [[1, 0, 0, 1]]] + [[ints(n, 0, 1)] for n in (6, 9, 20, 60, 120)] + [[[1] * 9000 + [0] + [1] * 9000]], ["1 <= len(cards) <= 20000"], "O(n)", "O(1)")

E("odd-house-parades", "Odd House Parades", "sliding-window", "stretching-window", "medium", "count-number-of-nice-subarrays",
  "A parade passes a run of neighbouring houses. `houses` lists the house numbers in the order they stand. The mayor wants exactly `k` odd numbers along the way. Return how many different runs are possible.",
  '''
def odd_house_parades(houses, k):
    def at_most(limit):
        if limit < 0:
            return 0
        start = odd = runs = 0
        for end, number in enumerate(houses):
            odd += number % 2
            while odd > limit:
                odd -= houses[start] % 2
                start += 1
            # Every start inside the window gives one run ending here.
            runs += end - start + 1
        return runs

    return at_most(k) - at_most(k - 1)''', '''
def odd_house_parades(houses, k):
    count = 0
    for i in range(len(houses)):
        odd = 0
        for h in houses[i:]:
            odd += h % 2
            count += odd == k
    return count''',
  [(("return at_most(k) - at_most(k - 1)", "return at_most(k)"), "misread"), ('''
def odd_house_parades(houses, k):
    start = odd = runs = 0
    for number in houses:
        odd += number % 2
        while odd > k:
            odd -= houses[start] % 2
            start += 1
        runs += odd == k
    return runs''', "misread")],
  ["How many runs end at a given house and have at most k odd numbers?", "'Exactly k' is 'at most k' without 'at most k - 1'.", "With a sliding window it is easy to count runs with at most a given number of odd houses: each end adds the length of its window. Count for k and for k - 1 and subtract."],
  [[[1, 1, 2, 1, 1], 3], [[2, 4, 6], 1]], ["The first four houses and the last four.", ""], lambda: [[[], 1], [[1], 1], [[2, 2], 0], [[2, 1, 2], 1]] + [[ints(n, 1, 9), k] for n, k in ((5, 1), (8, 2), (15, 3), (40, 5), (90, 0), (20000, 700))], ["0 <= len(houses) <= 20000", "0 <= k"], "O(n)", "O(1)")

E("raise-to-match", "Raise to Match", "sliding-window", "stretching-window", "medium", "frequency-of-the-most-frequent-element",
  "`heights` lists the heights of plant pots. You have `soil` handfuls of soil, and each handful raises one pot by 1. Pots can only be raised. Return the largest number of pots that can end up at the same height.",
  '''
def raise_to_match(heights, soil):
    heights = sorted(heights)
    start = total = best = 0
    for end, height in enumerate(heights):
        total += height
        # Soil needed to lift the whole window to its highest pot.
        while height * (end - start + 1) - total > soil:
            total -= heights[start]
            start += 1
        best = max(best, end - start + 1)
    return best''', '''
def raise_to_match(heights, soil):
    best = 0
    for goal in set(heights):
        left, count = soil, 0
        for h in sorted((h for h in heights if h <= goal), reverse=True):
            left -= goal - h
            if left < 0:
                break
            count += 1
        best = max(best, count)
    return best''',
  [(("    heights = sorted(heights)\n", ""), "misread"), (("- total > soil:", "- total >= soil:"), "off_by_one")],
  ["To which height is it worth raising pots?", "Sort the pots. The best choice is a run just below some pot.", "Slide a window over the sorted heights. Lifting it to its highest pot costs that height times the size, minus the sum. While this is more than the soil you have, drop the lowest pot."],
  [[[1, 2, 4], 5], [[3, 9, 6], 2]], ["Raise 1 by 3 and 2 by 2.", "No two pots can meet."], lambda: [[[4], 0], [[2, 2], 0], [[1, 1, 1, 9], 3]] + [[ints(n, 1, 20), k] for n, k in ((4, 5), (7, 9), (12, 15), (30, 0), (60, 80), (90, 300))] + [[ints(15000, 1, 90000), 10**7]], ["1 <= len(heights) <= 15000", "0 <= soil"], "O(n log n)", "O(n)")

E("steady-drone-flight", "Steady Drone Flight", "sliding-window", "stretching-window", "medium", "longest-continuous-subarray-with-absolute-diff-less-than-or-equal-to-limit",
  "`heights` is the height of a drone at every second. A stretch of flight is steady if its highest and lowest points differ by at most `limit`. Return the length of the longest steady stretch.",
  '''
def steady_drone_flight(heights, limit):
    high, low = deque(), deque()
    start = best = 0
    for end, height in enumerate(heights):
        # high stays falling and low stays rising, so their fronts are the extremes.
        while high and heights[high[-1]] < height:
            high.pop()
        while low and heights[low[-1]] > height:
            low.pop()
        high.append(end)
        low.append(end)
        while heights[high[0]] - heights[low[0]] > limit:
            start += 1
            if high[0] < start:
                high.popleft()
            if low[0] < start:
                low.popleft()
        best = max(best, end - start + 1)
    return best''', '''
def steady_drone_flight(heights, limit):
    best = 0
    for i in range(len(heights)):
        hi = lo = heights[i]
        for j in range(i, len(heights)):
            hi, lo = max(hi, heights[j]), min(lo, heights[j])
            if hi - lo > limit:
                break
            best = max(best, j - i + 1)
    return best''',
  [(("while heights[high[0]] - heights[low[0]] > limit:", "while heights[high[0]] - heights[low[0]] >= limit and start < end:"), "off_by_one"), ('''
def steady_drone_flight(heights, limit):
    start = best = 0
    for end in range(len(heights)):
        if end and abs(heights[end] - heights[end - 1]) > limit:
            start = end
        best = max(best, end - start + 1)
    return best''', "misread")],
  ["When a stretch is not steady, does it help to make it longer?", "Stretch a window and always know its highest and lowest value.", "Keep two queues of places: one with falling heights, one with rising heights. Their fronts are the highest and the lowest point. While these differ too much, move the start and drop places that leave the window."],
  [[[8, 2, 4, 7], 4], [[10, 1, 2, 4, 7, 2], 5]], ["2 4 or 4 7.", "2 4 7 2"], lambda: [[[5], 0], [[1, 1, 1], 0], [[1, 5], 3]] + [[ints(n, 0, 20), k] for n, k in ((5, 6), (9, 10), (20, 8), (60, 15), (90, 19))] + [[[i % 7 for i in range(18000)], 6]], ["1 <= len(heights) <= 18000", "0 <= limit"], "O(n)", "O(n)")

E("exactly-k-flavours", "Exactly K Flavours", "sliding-window", "stretching-window", "hard", "subarrays-with-k-different-integers",
  "Sweets lie in a row, and `sweets[i]` is the flavour of sweet i. A box is filled with a run of neighbouring sweets. Return how many different runs hold exactly `k` different flavours. Two runs are different if they start or end at different places.",
  '''
def exactly_k_flavours(sweets, k):
    def at_most(limit):
        count = Counter()
        start = runs = 0
        for end, flavour in enumerate(sweets):
            count[flavour] += 1
            while len(count) > limit:
                count[sweets[start]] -= 1
                if count[sweets[start]] == 0:
                    del count[sweets[start]]
                start += 1
            runs += end - start + 1
        return runs

    # Runs with at most k flavours, without those with fewer.
    return at_most(k) - at_most(k - 1)''', '''
def exactly_k_flavours(sweets, k):
    count = 0
    for i in range(len(sweets)):
        seen = set()
        for s in sweets[i:]:
            seen.add(s)
            count += len(seen) == k
    return count''',
  [(("return at_most(k) - at_most(k - 1)", "return at_most(k)"), "misread"), (("at_most(k) - at_most(k - 1)", "at_most(k) - at_most(k + 1)"), "off_by_one")],
  ["Why is one window not enough when you need exactly k?", "Counting runs with at most k flavours is easy. How does that help?", "For every end, a window with at most k flavours gives as many runs as it has sweets. Do this for k and for k - 1. The difference is the number of runs with exactly k."],
  [[[1, 2, 1, 2, 3], 2], [[1, 1], 1]], ["12, 21, 12, 23, 121, 212 and 1212.", "Each sweet alone, and both together."],
  lambda: [[[4], 1], [[4], 2], [[1, 2, 3], 3]] + [[ints(n, 1, m), k] for n, m, k in ((5, 3, 2), (8, 3, 3), (12, 4, 2), (30, 5, 3), (80, 9, 4), (15000, 50, 20))] + [[[1, 2, 1, 3, 4], 3]], ["1 <= len(sweets) <= 15000", "1 <= k"], "O(n)", "O(k)")
