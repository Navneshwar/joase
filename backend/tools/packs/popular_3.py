"""Well-known LeetCode questions, third part. See popular_1.py for how these packs work."""
import random
from placement_1 import bst, ints, word
from popular_1 import N1, T, grid, pack, tree, words
r = random.randint
P, E = pack()

E("sort-an-array", "sort-by-hand", "Sorting by Hand", "arrays", "rewrite-in-place",
  "Sort the numbers from small to large and return them as a list. Write the sorting yourself, without `sorted` or `.sort`. It must also be fast for long lists.",
  '''
def f(numbers):
    if len(numbers) < 2:
        return numbers
    middle = len(numbers) // 2
    left, right = f(numbers[:middle]), f(numbers[middle:])
    # Merge two sorted halves: always take the smaller front number.
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged + left[i:] + right[j:]''', '''
def f(numbers):
    return sorted(numbers)''',
  [((" + left[i:] + right[j:]", ""), "missed_empty"), '''
def f(numbers):
    numbers = numbers[:]
    for i in range(len(numbers) - 1):
        if numbers[i] > numbers[i + 1]:
            numbers[i], numbers[i + 1] = numbers[i + 1], numbers[i]
    return numbers'''],
  ["If both halves were already sorted, how would you put them together?", "Compare the two front numbers and take the smaller one, again and again.", "Merge sort: cut the list in half, sort each half with the same function and merge them. Lists with one number are already sorted."],
  [[[8, 3, 5, 1, 9, 3]], [[2, -4]]], ["The 3 appears twice.", "Negative numbers come first."],
  lambda: [[[1]], [[2, 1]], [[1, 2]], [[5, 5, 5]], [[3, 2, 1]]] + [[ints(n, -50, 50)] for n in (5, 9, 20, 60)] + [[ints(9000, -50000, 50000)], [list(range(9000, 0, -1))]],
  ["1 <= len(numbers) <= 50000", "-50000 <= numbers[i] <= 50000"], "O(n log n)", "O(n)")

E("maximum-product-of-two-elements-in-an-array", "two-best-throws", "The Two Best Throws", "arrays", "one-pass",
  "Choose two different places in the list `throws`. Subtract 1 from both numbers and multiply the results. Return the largest value you can get. All numbers are at least 1.",
  '''
def f(throws):
    best = second = 0
    for throw in throws:
        if throw > best:
            best, second = throw, best
        elif throw > second:
            second = throw
    return (best - 1) * (second - 1)''', '''
def f(throws):
    return max((a - 1) * (b - 1) for a, b in combinations(throws, 2))''',
  [(("best, second = throw, best", "best = throw"), "pointer_not_moved"), (("(best - 1) * (second - 1)", "best * second"), "misread")],
  ["Which two numbers give the largest product?", "The two largest ones.", "Find the largest and the second largest number in one walk. A new record pushes the old one to second place. Then subtract 1 from both and multiply."],
  [[[4, 9, 6, 2]], [[7, 7]]], ["8 * 5.", "6 * 6."],
  lambda: [[[1, 1]], [[1, 9]], [[2, 5, 5]], [[1, 2, 3, 4]], [[4, 3, 2, 1]]] + [[ints(n, 1, 1000)] for n in (3, 5, 9, 30, 500)],
  ["2 <= len(throws) <= 500", "1 <= throws[i] <= 1000"], "O(n)", "O(1)")

E("flipping-an-image", "mirror-and-negative", "Mirror and Negative", "arrays", "matrix-walk",
  "A black and white picture is a square grid of 0 and 1. First mirror it, so that every row is reversed. Then turn every 0 into 1 and every 1 into 0. Return the new picture.",
  '''
def f(picture):
    return [[1 - pixel for pixel in reversed(row)] for row in picture]''', '''
def f(picture):
    n = len(picture)
    return [[picture[i][n - 1 - j] ^ 1 for j in range(n)] for i in range(n)]''',
  [(("reversed(row)", "row"), "misread"), (("for row in picture", "for row in reversed(picture)"), "misread")],
  ["Which short calculation turns 0 into 1 and 1 into 0?", "1 - pixel.", "Go through the rows. Read each row from the back and write 1 - pixel."],
  [[[[1, 0, 0], [0, 1, 1], [1, 1, 1]]], [[[1, 0], [0, 0]]]], ["The first row becomes 0 0 1 and then 1 1 0.", "0 1 becomes 1 0, and 0 0 becomes 1 1."],
  lambda: [[[[1]]], [[[0]]], [[[1, 1], [0, 0]]]] + [[grid(n, n, 0, 1)] for n in (2, 3, 3, 4, 5, 8, 20)],
  ["1 <= size <= 20"], "O(n * n)", "O(n * n)")

E("sum-of-square-numbers", "two-square-gardens", "Two Square Gardens", "two-pointers", "opposite-ends",
  "You have exactly `area` square tiles and want to lay two square gardens with them, using all tiles. A garden may also have side length 0, and both may be equal. Return True if it is possible, so if a * a + b * b == area for whole numbers a and b.",
  '''
def f(area):
    a, b = 0, math.isqrt(area)
    while a <= b:
        total = a * a + b * b
        if total == area:
            return True
        if total < area:
            a += 1
        else:
            b -= 1
    return False''', '''
def f(area):
    rest, p = area, 2
    while p * p <= rest:
        count = 0
        while rest % p == 0:
            rest //= p
            count += 1
        if p % 4 == 3 and count % 2:
            return False
        p += 1
    return rest % 4 != 3''',
  [(("while a <= b", "while a < b"), "off_by_one"), (("a, b = 0", "a, b = 1"), "wrong_start")],
  ["How large can one side be at most?", "At most the square root of the area.", "Start with one side 0 and the other at the square root. If the sum is too small, make the small side longer. If it is too large, make the large side shorter."],
  [[52], [22]], ["4 * 4 + 6 * 6.", "22 - 16 = 6 and 22 - 9 = 13 are no squares, and so on."],
  lambda: [[0], [1], [2], [3], [4], [8], [7], [98], [2147483600], [2147482647], [999999999], [r(1, 10**4)], [2 * 30000**2]],
  ["0 <= area <= 2147483647"], "O(square root of area)", "O(1)")

E("find-greatest-common-divisor-of-array", "same-size-gift-bags", "The Smallest and the Largest Box", "others", "number-theory",
  "Take the smallest and the largest number in `boxes`. Return their greatest common divisor, the largest number that divides both without a rest.",
  '''
def f(boxes):
    a, b = min(boxes), max(boxes)
    # Euclid: the common divisors stay the same if you go on with the rest.
    while a:
        a, b = b % a, a
    return b''', '''
def f(boxes):
    low, high = min(boxes), max(boxes)
    return next(d for d in range(low, 0, -1) if low % d == 0 and high % d == 0)''',
  [(("a, b = min(boxes), max(boxes)", "a, b = boxes[0], boxes[-1]"), "misread"), (("return b", "return min(boxes)"), "misread")],
  ["Which two numbers matter?", "Only the smallest and the largest. Then use Euclid's rule.", "Replace the pair (a, b) by (b % a, a) until a is 0. Then b is the greatest common divisor."],
  [[[18, 7, 24, 12, 30]], [[5, 8]]], ["7 and 30 share only 1.", "5 and 8 share only 1."],
  lambda: [[[3, 3]], [[2, 10]], [[12, 18, 15]], [[1000, 10, 500]], [[9, 6, 12]]] + [[[k * x for x in ints(n, 1, 40)]] for n, k in ((3, 4), (5, 6), (9, 25), (40, 10), (900, 7))],
  ["2 <= len(boxes) <= 1000", "1 <= boxes[i] <= 1000"], "O(n)", "O(1)")

E("jump-game-iii", "frog-find-zero", "The Frog Looks for Zero", "graphs", "breadth-first-search",
  "A frog sits on the stone `start` of a row. From stone i it can jump exactly `power[i]` stones to the left or exactly `power[i]` stones to the right, but not out of the row. Return True if it can reach any stone with the number 0.",
  '''
def f(power, start):
    seen = {start}
    queue = deque([start])
    while queue:
        i = queue.popleft()
        if power[i] == 0:
            return True
        for j in (i - power[i], i + power[i]):
            # Without the set, the frog could jump in circles for ever.
            if 0 <= j < len(power) and j not in seen:
                seen.add(j)
                queue.append(j)
    return False''', '''
def f(power, start):
    good = {i for i, p in enumerate(power) if p == 0}
    while True:
        more = {i for i, p in enumerate(power) if i not in good and (i - p in good or i + p in good)}
        if not more:
            return start in good
        good |= more''',
  [(("(i - power[i], i + power[i])", "(i + power[i],)"), "misread"), (("0 <= j < len(power)", "j < len(power)"), "python_slip")],
  ["Which stones can the frog reach?", "Search them step by step and mark each stone you have seen.", "Start a breadth-first search at the start stone. From each stone try both jumps. If you reach a stone with 0, the answer is True."],
  [[[3, 2, 1, 4, 0, 2], 5], [[2, 0, 2, 9], 0]], ["From 5 to 3 there is no way on, so the frog is stuck there.", "It jumps between stones 0 and 2 for ever."],
  lambda: [[[0], 0], [[1, 1, 0], 0], [[4, 2, 3, 0, 3, 1, 2], 5], [[3, 0, 2, 1, 2], 2], [[1, 2, 0], 2]] + [(lambda a: [a, r(0, n - 1)])(ints(n, 1, max(2, n // 2)) if n % 2 else ints(n - 1, 1, 4) + [0]) for n in (4, 6, 9, 14, 30, 61)] + [[[2] * 9000 + [0], 0]],
  ["1 <= len(power) <= 50000", "0 <= start < len(power)"], "O(n)", "O(n)")

E("the-skyline-problem", "city-paper-cutout", "The Outline of the City", "heap", "event-sweep",
  "Each house is a rectangle on the ground: `houses[i]` is `[left, right, height]`. The list is sorted by `left`. Seen from far away, the houses form one outline. Return it as a list of points `[x, height]`, from left to right: one point for every x where the height of the outline changes, with the new height. The last point has height 0.",
  '''
def f(houses):
    outline = []
    # The heap shows the tallest house first, with its right end.
    active = []
    i = 0
    for x in sorted({edge for left, right, _ in houses for edge in (left, right)}):
        while i < len(houses) and houses[i][0] <= x:
            heappush(active, (-houses[i][2], houses[i][1]))
            i += 1
        # Houses that ended may stay in the heap until they are on top.
        while active and active[0][1] <= x:
            heappop(active)
        height = -active[0][0] if active else 0
        if not outline or outline[-1][1] != height:
            outline.append([x, height])
    return outline''', '''
def f(houses):
    points = []
    for x in sorted({e for a, b, _ in houses for e in (a, b)}):
        height = max((h for a, b, h in houses if a <= x < b), default=0)
        if (points[-1][1] if points else 0) != height:
            points.append([x, height])
    return points''',
  [(("active[0][1] <= x", "active[0][1] < x"), "off_by_one"), (("        if not outline or outline[-1][1] != height:\n            outline.append", "        if True:\n            outline.append"), "wrong_duplicates")],
  ["At which places can the outline change?", "Only at the left and right edges of houses.", "Go through all edges from left to right. Add the houses that start, remove from the top of the heap those that have ended. The tallest one left gives the height. Write a point only if the height is new."],
  [[[[1, 5, 4], [3, 8, 6], [10, 12, 3]]], [[[0, 2, 5], [2, 4, 5]]]], ["The outline rises at 1 and 3 and falls at 8. The last house stands alone.", "Two houses of the same height look like one."],
  lambda: [[[[1, 2, 1]]], [[[1, 9, 5], [2, 3, 9]]], [[[1, 5, 3], [1, 5, 7]]], [[[1, 5, 7], [2, 5, 9], [3, 5, 1]]]] + [[sorted([a, a + r(1, 12), r(1, 9)] for a in ints(n, 0, 3 * n))] for n in (4, 6, 9, 15, 40)] + [[sorted([a, a + r(1, 900), r(1, 10**6)] for a in ints(4000, 0, 10**5))]],
  ["1 <= len(houses) <= 10000", "0 <= left < right", "1 <= height"], "O(n log n)", "O(n)")

E("uncommon-words-from-two-sentences", "words-said-once", "Words Said Only Once", "hashing", "counting",
  "Two people each say a sentence, `a` and `b`. The words are separated by single spaces. Return all words that were said exactly once in total: once by one person and never by the other. The order does not matter.",
  '''
def f(a, b):
    # Once in total is the same as once in both sentences together.
    count = Counter(a.split() + b.split())
    return [word for word, times in count.items() if times == 1]''', '''
def f(a, b):
    x, y = a.split(), b.split()
    return [w for w in x if x.count(w) == 1 and w not in y] + [w for w in y if y.count(w) == 1 and w not in x]''',
  ['''
def f(a, b):
    return sorted(set(a.split()) ^ set(b.split()))'''],
  ["Do you need to look at both sentences separately?", "No. Count all words together.", "Split both sentences and count the words of both lists in one counter. The words with count 1 are the answer."],
  [["the tea is hot", "the hot soup"], ["go go", "stop"]], ["the and hot were said twice.", "go was said twice by the same person."],
  lambda: [["a", "a"], ["a", "b"], ["a b", "b a"], ["a a b", "c"]] + [[" ".join(words(n, 2, "abc")), " ".join(words(m, 2, "abc"))] for n, m in ((3, 4), (6, 5), (9, 9), (20, 15), (40, 40), (60, 5))],
  ["1 <= len(a), len(b) <= 200"], "O(n + m)", "O(n + m)", compare="return_unordered")

E("delete-columns-to-make-sorted", "sorted-seat-columns", "Columns out of Order", "arrays", "matrix-walk",
  "`rows` holds texts of the same length, written below each other. Read the letters of one column from top to bottom. A column is in order if its letters never go back in the alphabet. Return the number of columns that are not in order.",
  '''
def f(rows):
    # zip(*rows) reads the texts column by column.
    return sum(any(a > b for a, b in zip(column, column[1:])) for column in zip(*rows))''', '''
def f(rows):
    bad = 0
    for j in range(len(rows[0])):
        column = [row[j] for row in rows]
        bad += column != sorted(column)
    return bad''',
  ['''
def f(rows):
    return sum(any(a > b for a, b in zip(row, row[1:])) for row in rows)''', (("a > b", "a >= b"), "off_by_one")],
  ["How do you get the letters of one column?", "Take the same place in each text, or use zip(*rows).", "For each column compare every letter with the one below. If one is larger than the next, the column is out of order. Count these columns."],
  [[["cab", "daa", "eac"]], [["zyx"]]], ["Column 3 reads b, a, c. The others are in order.", "One row is always in order."],
  lambda: [[["a"]], [["a", "b"]], [["b", "a"]], [["aa", "aa"]], [["az", "by", "cx"]]] + [[[word(m, "abcd") for _ in range(n)]] for n, m in ((2, 4), (3, 6), (4, 9), (3, 40), (100, 100))],
  ["1 <= len(rows) <= 100", "1 <= len(rows[i]) <= 1000"], "O(rows * columns)", "O(rows)")

E("student-attendance-record-i", "perfect-attendance-card", "The Attendance Card", "arrays", "one-pass",
  "A card has one letter per day: `A` for absent, `L` for late, `P` for present. A student gets an award if they were absent on fewer than 2 days in total and never late on 3 or more days in a row. Return True if the student gets it.",
  '''
def f(card):
    return card.count("A") < 2 and "LLL" not in card''', '''
def f(card):
    absent = late = 0
    for day in card:
        late = late + 1 if day == "L" else 0
        absent += day == "A"
        if late == 3 or absent == 2:
            return False
    return True''',
  [(('"LLL" not in card', 'card.count("L") < 3'), "misread"), (('card.count("A") < 2', 'card.count("A") <= 2'), "off_by_one")],
  ["Which two rules must both be true?", "Count the A days, and look for three L days in a row.", "The number of A must be below 2, and the text LLL must not be in the card. Late days that are not in a row do no harm."],
  [["LPLALP"], ["PLLLP"]], ["One day absent, and never three late days in a row.", "Three late days in a row."],
  lambda: [["P"], ["A"], ["AA"], ["LL"], ["LLL"], ["LLPLL"], ["APPA"]] + [[word(n, "PPPLLA")] for n in (4, 6, 9, 14)] + [["PLL" * 300 + "A"]],
  ["1 <= len(card) <= 1000"], "O(n)", "O(1)")

E("sum-of-unique-elements", "only-single-coins", "Coins without a Twin", "hashing", "counting",
  "Return the sum of all numbers that appear exactly once in the list `coins`.",
  '''
def f(coins):
    return sum(coin for coin, times in Counter(coins).items() if times == 1)''', '''
def f(coins):
    return sum(coin for i, coin in enumerate(coins) if coin not in coins[:i] + coins[i + 1:])''',
  ['''
def f(coins):
    return sum(set(coins))''', (("times == 1", "times % 2 == 1"), "misread")],
  ["When does a number count?", "Only if it has no second copy.", "Count all numbers. Add up those with the count 1."],
  [[[5, 2, 5, 9]], [[3, 3]]], ["2 + 9.", "No single coin."],
  lambda: [[[1]], [[1, 2, 3]], [[4, 4, 4]], [[4, 4, 4, 1]], [[1, 1, 2, 2]]] + [[ints(n, 1, 12)] for n in (4, 7, 12, 30)] + [[ints(100, 1, 100)]],
  ["1 <= len(coins) <= 100", "1 <= coins[i] <= 100"], "O(n)", "O(n)")

E("number-of-matching-subsequences", "words-hidden-in-order", "Words Hidden in a Long Text", "hashing", "group-by-key",
  "A word is hidden in `text` if you can get it by crossing out letters of the text, without changing the order. Return how many entries of `words` are hidden in the text. Words that appear twice in the list count twice. The text can be long, so walk through it only once.",
  '''
def f(text, words):
    # Each word waits for its next letter.
    waiting = defaultdict(list)
    for word in words:
        waiting[word[0]].append(iter(word[1:]))
    hidden = 0
    for letter in text:
        for rest in waiting.pop(letter, []):
            following = next(rest, None)
            if following is None:
                hidden += 1
            else:
                waiting[following].append(rest)
    return hidden''', '''
def f(text, words):
    def fits(word):
        letters = iter(text)
        return all(c in letters for c in word)
    return sum(map(fits, words))''',
  ['''
def f(text, words):
    return sum(word in text for word in words)''', '''
def f(text, words):
    return sum(not Counter(word) - Counter(text) for word in words)'''],
  ["What does a word need to go on?", "Only its next letter. So put it into a group for this letter.", "Make one group for each letter. When a letter comes in the text, take all words of its group. Each one moves to the group of its next letter, or it is complete."],
  [["marble", ["mae", "male", "bar", "e"]], ["go", ["og", "go", "go"]]], ["mae, male and e are hidden. bar has the wrong order.", "go is in the list twice."],
  lambda: [["a", ["a"]], ["a", ["b", "aa"]], ["abc", ["abc", "abcd"]], ["aab", ["ab", "ba", "aab"]]] + [[word(n, "abc"), words(m, 5, "abc")] for n, m in ((6, 5), (10, 8), (20, 15), (50, 40), (90, 90))] + [[word(9000, "abcdef"), words(1500, 12, "abcdefg")]],
  ["1 <= len(text) <= 50000", "1 <= len(words) <= 5000", "1 <= len(words[i]) <= 50"], "O(len(text) + total length of words)", "O(number of words)")

E("trapping-rain-water-ii", "rain-on-the-roof-grid", "Rain on the Roof Garden", "heap", "event-sweep",
  "A roof garden is a grid of blocks with different heights. After heavy rain, water stands wherever it cannot run off over the edge. Water flows up, down, left and right to blocks that are lower or equal in level. Return how many units of water stay on the roof.",
  '''
def f(roof):
    rows, columns = len(roof), len(roof[0])
    heap = [(roof[r][c], r, c) for r in range(rows) for c in range(columns) if r in (0, rows - 1) or c in (0, columns - 1)]
    seen = {(r, c) for _, r, c in heap}
    heapify(heap)
    water = 0
    while heap:
        # The lowest place of the wall decides how high water can stand behind it.
        level, r, c = heappop(heap)
        for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= a < rows and 0 <= b < columns and (a, b) not in seen:
                seen.add((a, b))
                water += max(0, level - roof[a][b])
                heappush(heap, (max(level, roof[a][b]), a, b))
    return water''', '''
def f(roof):
    n, m = len(roof), len(roof[0])
    top = max(map(max, roof))
    level = [[roof[i][j] if i in (0, n - 1) or j in (0, m - 1) else top for j in range(m)] for i in range(n)]
    changed = True
    while changed:
        changed = False
        for i in range(1, n - 1):
            for j in range(1, m - 1):
                new = max(roof[i][j], min(level[i + 1][j], level[i - 1][j], level[i][j + 1], level[i][j - 1]))
                if new < level[i][j]:
                    level[i][j] = new
                    changed = True
    return sum(map(sum, level)) - sum(map(sum, roof))''',
  [(("(max(level, roof[a][b]), a, b)", "(roof[a][b], a, b)"), "misread"), '''
def f(roof):
    turned = list(zip(*roof))
    total = 0
    for i in range(1, len(roof) - 1):
        for j in range(1, len(roof[0]) - 1):
            wall = min(max(roof[i][:j]), max(roof[i][j + 1:]), max(turned[j][:i]), max(turned[j][i + 1:]))
            total += max(0, wall - roof[i][j])
    return total'''],
  ["Where does the water run off first?", "At the lowest place of the outer wall.", "Put all blocks of the edge into a heap. Take the lowest one and look at its neighbours. A lower neighbour fills up to this level. Then the neighbour becomes part of the wall, with the higher of the two values."],
  [[[[5, 5, 5, 5], [5, 1, 2, 5], [5, 5, 3, 5]]], [[[4, 4], [4, 1]]]], ["Water stands at level 3 because of the low block at the edge: 2 + 1.", "Every block is at the edge."],
  lambda: [[[[1]]], [[[3, 3, 3], [3, 0, 3], [3, 3, 3]]], [[[3, 3, 3], [3, 0, 1], [3, 3, 3]]], [[[9, 9, 9, 9, 9], [9, 1, 8, 1, 9], [9, 9, 2, 9, 9]]]] + [[grid(n, m, 0, 9)] for n, m in ((4, 4), (5, 6), (7, 7), (9, 12), (14, 14))] + [[grid(70, 70, 0, 1000)]],
  ["1 <= rows, columns <= 200", "0 <= height <= 20000"], "O(rows * columns * log(rows * columns))", "O(rows * columns)")

E("maximum-product-of-word-lengths", "strangers-in-letters", "Two Words without a Common Letter", "others", "bit-tricks",
  "Choose two words from the list that have no letter in common. Return the largest product of their lengths, or 0 if there are no two such words.",
  '''
def f(words):
    longest = {}
    for word in words:
        # One bit for each letter of the alphabet.
        mask = 0
        for letter in word:
            mask |= 1 << (ord(letter) - 97)
        longest[mask] = max(longest.get(mask, 0), len(word))
    return max((x * y for a, x in longest.items() for b, y in longest.items() if a & b == 0), default=0)''', '''
def f(words):
    return max((len(a) * len(b) for a, b in combinations(words, 2) if not set(a) & set(b)), default=0)''',
  [(("a & b == 0", "a != b"), "misread"), (("longest[mask] = max(longest.get(mask, 0), len(word))", "longest[mask] = len(word)"), "misread")],
  ["How can you compare the letters of two words in one step?", "Store the letters of a word as bits of one number.", "Give every letter one bit and combine them with OR. Two words share no letter if the AND of their numbers is 0. Keep only the longest word for each number."],
  [[["lamp", "desk", "book", "pin"]], [["ab", "bc"]]], ["lamp and desk give 4 * 4.", "Both have a b."],
  lambda: [[["a", "b"]], [["a", "a"]], [["a", "aa", "aaa"]], [["abc", "de", "ddd"]], [["bbbb", "b", "ac"]]] + [[words(n, 5, "abcdefg")] for n in (4, 7, 12, 30, 70)] + [[words(900, 9, "abcdefghijklm")]],
  ["2 <= len(words) <= 1000", "1 <= len(words[i]) <= 1000, only lower-case letters"], "O(n * n)", "O(n)")

E("minimum-recolors-to-get-k-consecutive-black-blocks", "paint-the-fence-black", "Paint the Fence", "sliding-window", "fixed-window",
  "A fence is a text of `W` for white and `B` for black boards. You may paint white boards black. Return the smallest number of boards you must paint so that at least `k` black boards stand side by side.",
  '''
def f(fence, k):
    white = fence[:k].count("W")
    fewest = white
    for i in range(k, len(fence)):
        # One board enters the window, one leaves it.
        white += (fence[i] == "W") - (fence[i - k] == "W")
        fewest = min(fewest, white)
    return fewest''', '''
def f(fence, k):
    return min(fence[i:i + k].count("W") for i in range(len(fence) - k + 1))''',
  [(("range(k, len(fence))", "range(k, len(fence) - 1)"), "off_by_one"), '''
def f(fence, k):
    return max(0, k - fence.count("B"))'''],
  ["For one group of k boards, how many must you paint?", "As many as are white in it.", "Slide a window of k boards along the fence and keep the number of white ones. The smallest number is the answer."],
  [["WBBWWBWB", 4], ["BB", 1]], ["W B B W needs 2, and no other place needs fewer.", "There is one already."],
  lambda: [["W", 1], ["B", 1], ["WW", 2], ["WBW", 1], ["WWB", 1], ["WBWBBBW", 2]] + [[word(n, "WB"), k] for n, k in ((6, 3), (10, 5), (20, 7), (60, 20), (100, 50))],
  ["1 <= k <= len(fence) <= 100"], "O(n)", "O(1)")

E("count-equal-and-divisible-pairs-in-an-array", "matching-lockers", "Matching Lockers", "arrays", "one-pass",
  "Lockers have the places 0, 1, 2 and so on, and `codes[i]` is the code of locker i. Return the number of pairs i < j with the same code for which i * j can be divided by `k`.",
  '''
def f(codes, k):
    pairs = 0
    for j in range(len(codes)):
        for i in range(j):
            if codes[i] == codes[j] and i * j % k == 0:
                pairs += 1
    return pairs''', '''
def f(codes, k):
    places = defaultdict(list)
    for i, code in enumerate(codes):
        places[code].append(i)
    return sum(a * b % k == 0 for row in places.values() for a, b in combinations(row, 2))''',
  [(("i * j % k", "(i + 1) * (j + 1) % k"), "off_by_one"), (("i * j % k == 0", "codes[i] * codes[j] % k == 0"), "misread")],
  ["What must you divide by k, the codes or the places?", "The product of the places.", "Try all pairs i < j. Check both rules: equal codes, and i * j % k == 0. Place 0 always works, because 0 can be divided by everything."],
  [[[4, 1, 4, 4, 1], 2], [[1, 2, 3], 1]], ["Places 0 2, 0 3, 2 3 and 1 4.", "All codes are different."],
  lambda: [[[5], 1], [[5, 5], 9], [[5, 5, 5], 1], [[1, 2, 2], 3], [[1, 2, 2, 2], 3]] + [[ints(n, 1, 3), k] for n, k in ((5, 2), (8, 3), (12, 4), (30, 6), (100, 10))],
  ["1 <= len(codes) <= 100", "1 <= k <= 100"], "O(n * n)", "O(1)")

E("base-7", "week-counting-system", "Counting in Weeks", "others", "number-theory",
  "A people counts only with the digits 0 to 6, so their numbers have base 7. Write `number` in base 7 and return it as a text. Negative numbers get a minus sign in front.",
  '''
def f(number):
    if number == 0:
        return "0"
    rest, digits = abs(number), ""
    while rest:
        rest, digit = divmod(rest, 7)
        # The last digit comes first, so write from right to left.
        digits = str(digit) + digits
    return "-" + digits if number < 0 else digits''', '''
def f(number):
    if number < 0:
        return "-" + f(-number)
    if number < 7:
        return str(number)
    return f(number // 7) + str(number % 7)''',
  [(("str(digit) + digits", "digits + str(digit)"), "wrong_order"), (('    if number == 0:\n        return "0"\n', ""), "missed_empty")],
  ["What is the last digit in base 7?", "The rest after dividing by 7.", "Divide by 7 again and again. Each rest is the next digit, from right to left. Take care of 0 and of the minus sign."],
  [[60], [-8]], ["1 * 49 + 1 * 7 + 4.", "8 is one 7 and 1."],
  lambda: [[0], [1], [6], [7], [-7], [48], [49], [100], [-10000000], [10000000], [r(50, 5000)], [-r(50, 5000)]],
  ["-10000000 <= number <= 10000000"], "O(log n)", "O(log n)")

# ---------------------------------------------------------------- 13
E("sort-characters-by-frequency", "popular-letters-first", "Popular Letters First", "hashing", "counting",
  "Sort the characters of `text` so that the most frequent one comes first. All copies of a character stand together. If two characters appear equally often, the one that comes first in the text comes first. Upper and lower case are different characters.",
  '''
def f(text):
    count = Counter(text)
    # A Counter keeps the order of the first appearance, and sorted does not change ties.
    order = sorted(count, key=lambda c: -count[c])
    return "".join(c * count[c] for c in order)''', '''
def f(text):
    return "".join(sorted(text, key=lambda c: (-text.count(c), text.index(c))))''',
  ['''
def f(text):
    return "".join(sorted(text, key=lambda c: -text.count(c)))''', (("-count[c]", "count[c]"), "wrong_order")],
  ["What must you know before you can sort?", "How often each character appears.", "Count the characters. Sort the different characters by their count, largest first. Then write each one as often as it appears."],
  [["bananas"], ["Aab"]], ["a appears three times, n twice.", "Every character appears once."],
  lambda: [["a"], ["ab"], ["ba"], ["abab"], ["baab"], ["zzyx"]] + [[word(n, "abcdE")] for n in (6, 10, 20, 60, 90)] + [[word(9000, "abcdefgh")]],
  ["1 <= len(text) <= 100000"], "O(n)", "O(n)")

E("robot-return-to-origin", "vacuum-robot-home", "Is the Robot Home Again?", "others", "simulation",
  "A vacuum robot starts at its station. `moves` is a text of `U` up, `D` down, `L` left and `R` right, one step each. Return True if the robot is back at the station at the end.",
  '''
def f(moves):
    x = y = 0
    for move in moves:
        if move == "U":
            y += 1
        elif move == "D":
            y -= 1
        elif move == "L":
            x -= 1
        else:
            x += 1
    return x == 0 and y == 0''', '''
def f(moves):
    return moves.count("U") == moves.count("D") and moves.count("L") == moves.count("R")''',
  [(("x == 0 and y == 0", "x + y == 0"), "misread"), (("x == 0 and y == 0", "x == 0 or y == 0"), "misread")],
  ["When do two moves cancel each other?", "Up and down do, and left and right do.", "Follow the robot with x and y, or simply count: as many U as D and as many L as R."],
  [["ULDR"], ["UR"]], ["Once round a square.", "One step up and one to the right."],
  lambda: [["U"], ["UD"], ["LLRR"], ["UL"], ["UDL"], ["DDUU"]] + [["".join(random.sample(s, len(s)))] for s in ("UDUDLR", "LRLRUUDD" * 2, "UDLR" * 20 + "U")] + [[word(n, "UDLR")] for n in (4, 8, 9000)],
  ["1 <= len(moves) <= 20000"], "O(n)", "O(1)")

def alien_case(n, fair):
    order = "".join(random.sample("abcdefghijklmnopqrstuvwxyz", 26))
    w = words(n, 4, "abcd")
    if fair: w.sort(key=lambda s: [order.index(c) for c in s])
    return [w, order]

E("verifying-an-alien-dictionary", "strange-alphabet-list", "Sorted in a Strange Alphabet", "hashing", "hash-lookup",
  "A people uses the small letters a to z, but in the order given by `alphabet`. Return True if `words` is sorted by this alphabet. As in every dictionary, a word comes before a longer word that starts with it. Equal words may follow each other.",
  '''
def f(words, alphabet):
    place = {letter: i for i, letter in enumerate(alphabet)}
    # Lists are compared from left to right, and a shorter one that fits comes first.
    keys = [[place[letter] for letter in word] for word in words]
    return all(a <= b for a, b in zip(keys, keys[1:]))''', '''
def f(words, alphabet):
    for first, second in zip(words, words[1:]):
        for x, y in zip(first, second):
            if x != y:
                if alphabet.index(x) > alphabet.index(y):
                    return False
                break
        else:
            if len(first) > len(second):
                return False
    return True''',
  ['''
def f(words, alphabet):
    return words == sorted(words)''', '''
def f(words, alphabet):
    return all(alphabet.index(a[0]) <= alphabet.index(b[0]) for a, b in zip(words, words[1:]))'''],
  ["Which letter decides about two words?", "The first place where they differ.", "Store the place of every letter in the alphabet. Turn each word into a list of places. Then compare neighbours: Python compares lists exactly like a dictionary does."],
  [[["bob", "ab", "abc"], "bacdefghijklmnopqrstuvwxyz"], [["art", "ar"], "abcdefghijklmnopqrstuvwxyz"]], ["b comes before a here.", "ar must stand before art."],
  lambda: [[["a"], "zyxwvutsrqponmlkjihgfedcba"], [["b", "a"], "zyxwvutsrqponmlkjihgfedcba"], [["a", "b"], "zyxwvutsrqponmlkjihgfedcba"], [["ab", "ab"], "abcdefghijklmnopqrstuvwxyz"], [["ab", "aa"], "abcdefghijklmnopqrstuvwxyz"]] + [alien_case(n, fair) for n, fair in ((3, 1), (3, 0), (5, 1), (8, 1), (8, 0), (30, 1), (100, 1))],
  ["1 <= len(words) <= 100", "1 <= len(words[i]) <= 20"], "O(total length)", "O(total length)")

E("find-center-of-star-graph", "bicycle-wheel-hub", "The Hub of the Wheel", "graphs", "graph-depth-first",
  "A wheel has n points, 1 to n. One of them is the hub, and every other point is connected only with the hub. `spokes` holds these n - 1 connections as pairs, in any order. Return the number of the hub.",
  '''
def f(spokes):
    # The hub is on every spoke, so it is on the first two.
    a, b = spokes[0]
    return a if a in spokes[1] else b''', '''
def f(spokes):
    count = Counter(point for spoke in spokes for point in spoke)
    return max(count, key=count.get)''',
  [(("a if a in spokes[1] else b", "a"), "misread"), (("a if a in spokes[1] else b", "max(a, b)"), "misread")],
  ["On how many spokes is the hub?", "On all of them. No other point is on two.", "Look at the first two spokes. The point that is on both is the hub."],
  [[[[4, 2], [2, 7], [1, 2], [3, 2], [5, 2], [2, 6]]], [[[1, 2], [3, 1]]]], ["2 is on every spoke.", "1 is on both."],
  lambda: [(lambda hub, n: [[random.sample([hub, p], 2) for p in random.sample(range(1, n + 1), n) if p != hub]])(r(1, n), n) for n in (3, 3, 4, 5, 6, 8, 12, 30, 60, 5000)],
  ["3 <= n <= 100000"], "O(1)", "O(1)")

E("the-k-weakest-rows-in-a-matrix", "k-emptiest-shelves", "The Emptiest Shelves", "binary-search", "binary-search",
  "Each row of `shelves` is one shelf: first come the places with a book, written as 1, then the empty places, written as 0. Return the row numbers of the `k` shelves with the fewest books, the emptiest first. With a tie, the smaller row number comes first.",
  '''
def f(shelves, k):
    def books(shelf):
        # Find the first 0 with a binary search.
        low, high = 0, len(shelf)
        while low < high:
            middle = (low + high) // 2
            if shelf[middle] == 1:
                low = middle + 1
            else:
                high = middle
        return low
    order = sorted(range(len(shelves)), key=lambda i: (books(shelves[i]), i))
    return order[:k]''', '''
def f(shelves, k):
    left = {i: sum(row) for i, row in enumerate(shelves)}
    result = []
    for _ in range(k):
        i = min(left, key=lambda i: (left[i], i))
        result.append(i)
        del left[i]
    return result''',
  [(("(books(shelves[i]), i)", "(books(shelves[i]), -i)"), "wrong_order"), (("return order[:k]", "return order[-k:]"), "misread")],
  ["All 1s stand on the left. How do you count them quickly?", "The number of 1s is the place of the first 0.", "Count the books of each shelf with a binary search or simply with sum. Sort the row numbers by the count and then by the number. Take the first k."],
  [[[[1, 1, 0], [1, 0, 0], [1, 1, 1], [1, 0, 0]], 3], [[[1, 1], [0, 0]], 1]], ["Shelves 1 and 3 have one book, shelf 0 has two.", "Shelf 1 is empty."],
  lambda: [[[[1, 0], [1, 0]], 2], [[[1, 1], [1, 1]], 1], [[[0, 0], [0, 0], [1, 0]], 3]] + [[[(lambda b: [1] * b + [0] * (m - b))(r(0, m)) for _ in range(n)], k] for n, m, k in ((4, 3, 2), (6, 4, 4), (9, 5, 9), (20, 6, 7), (40, 30, 10), (100, 100, 50))],
  ["2 <= rows, columns <= 100", "1 <= k <= rows"], "O(rows * log columns + rows * log rows)", "O(rows)")

E("sort-integers-by-the-number-of-1-bits", "fewest-lamps-first", "Fewest Lamps First", "others", "bit-tricks",
  "Every number switches on one lamp for each 1 in its binary form. Sort the numbers by the number of lamps, fewest first. Numbers with equally many lamps are sorted from small to large. Return the new list.",
  '''
def f(numbers):
    def lamps(number):
        count = 0
        while number:
            # This removes the last 1.
            number &= number - 1
            count += 1
        return count
    return sorted(numbers, key=lambda number: (lamps(number), number))''', '''
def f(numbers):
    groups = defaultdict(list)
    for number in sorted(numbers):
        groups[bin(number).count("1")].append(number)
    return [number for count in sorted(groups) for number in groups[count]]''',
  [(("(lamps(number), number)", "lamps(number)"), "wrong_order"), (("(lamps(number), number)", "number"), "misread")],
  ["Which two things decide the order?", "The number of 1 bits, and then the number itself.", "Write a small function that counts the 1 bits. Sort with the pair of count and number as key."],
  [[[7, 8, 6, 3, 0, 1]], [[12, 5]]], ["0 has no lamp, 1 and 8 have one, 3 and 6 two, 7 three.", "Both have two lamps."],
  lambda: [[[0]], [[2, 1]], [[1, 2]], [[4, 2, 1, 8]], [[7, 3, 1, 0]]] + [[ints(n, 0, 200)] for n in (4, 7, 12, 40)] + [[ints(500, 0, 10000)]],
  ["1 <= len(numbers) <= 500", "0 <= numbers[i] <= 10000"], "O(n log n)", "O(n)")

E("the-kth-factor-of-n", "kth-even-sharing", "The k-th Divisor", "others", "number-theory",
  "Write down all positive numbers that divide `n` without a rest, from small to large. Return the `k`-th one, counted from 1, or -1 if there are fewer than k.",
  '''
def f(n, k):
    small, large = [], []
    d = 1
    while d * d <= n:
        if n % d == 0:
            small.append(d)
            # The partner belongs to the large half.
            if d * d != n:
                large.append(n // d)
        d += 1
    divisors = small + large[::-1]
    return divisors[k - 1] if k <= len(divisors) else -1''', '''
def f(n, k):
    divisors = [d for d in range(1, n + 1) if n % d == 0]
    return divisors[k - 1] if k <= len(divisors) else -1''',
  [(("            if d * d != n:\n                large.append(n // d)", "            large.append(n // d)"), "wrong_duplicates"), (("large[::-1]", "large"), "wrong_order")],
  ["How can you find all divisors without trying all numbers up to n?", "They come in pairs, d and n // d. Try d only up to the square root.", "Collect the small divisors in one list and their partners in another. The partners come from large to small, so turn this list round. Take care that a square root counts only once."],
  [[18, 5], [7, 3]], ["1, 2, 3, 6, 9 and 18.", "7 has only the divisors 1 and 7."],
  lambda: [[1, 1], [1, 2], [4, 2], [4, 3], [4, 4], [36, 5], [36, 6], [36, 9], [1000, 16], [997, 2], [720, r(1, 30)], [3600, 23]],
  ["1 <= k <= n or k <= 100", "1 <= n <= 1000000"], "O(square root of n)", "O(square root of n)")

E("increasing-order-search-tree", "comb-the-tree-straight", "Comb the Tree Straight", "trees", "search-tree-order",
  "Change a binary search tree into one long line: the smallest number becomes the root, no node has a left child, and every node has the next larger number as its right child. Return the new root.",
  '''
def f(root):
    start = end = TreeNode(0)
    def visit(node):
        nonlocal end
        if node:
            visit(node.left)
            # Cut the old left link and hang the node on the line.
            node.left = None
            end.right = node
            end = node
            visit(node.right)
    visit(root)
    return start.right''', '''
def f(root):
    values, queue = [], [root]
    for node in queue:
        if node:
            values.append(node.val)
            queue += [node.left, node.right]
    head = None
    for value in sorted(values, reverse=True):
        head = TreeNode(value, None, head)
    return head''',
  [(("            visit(node.left)\n            # Cut", "            # Cut"), "misread"), (("return start.right", "return start"), "off_by_one")],
  ["Which walk through a search tree gives the numbers in rising order?", "Left side, node, right side.", "Start with an extra node in front. During the walk, hang each node on the right of the last one and remove its left link. The answer is the node behind the extra one."],
  [[[6, 3, 8, None, 4]], [[2, 1]]], ["The line is 3, 4, 6, 8.", "1, then 2."],
  lambda: [[[1]], [[1, None, 2]], [[2, 1, 3]], [[3, 2, None, 1]]] + [[bst(random.sample(range(0, 9 * n), n))] for n in (4, 6, 9, 15, 40, 100)],
  ["1 <= number of nodes <= 100", "All numbers are different"], "O(n)", "O(height)", kinds=T, nodes_out=True)

E("find-players-with-zero-or-one-losses", "chess-club-losses", "Nobody Lost Twice", "hashing", "counting",
  "`matches` holds pairs `[winner, loser]`. Look only at players who played at least one match. Return two lists in one list: first all players who never lost, then all players who lost exactly once. Both lists are sorted from small to large.",
  '''
def f(matches):
    losses = Counter()
    for winner, loser in matches:
        # Adding 0 makes sure that the winner is known too.
        losses[winner] += 0
        losses[loser] += 1
    never = sorted(player for player, n in losses.items() if n == 0)
    once = sorted(player for player, n in losses.items() if n == 1)
    return [never, once]''', '''
def f(matches):
    lost = [b for _, b in matches]
    players = sorted({p for match in matches for p in match})
    return [[p for p in players if lost.count(p) == n] for n in (0, 1)]''',
  [(("        losses[winner] += 0\n", ""), "missed_empty"), (("return [never, once]", "return [once, never]"), "wrong_order")],
  ["Which players could you forget if you only count losses?", "Those who always won.", "Count the losses in a dictionary, and enter the winners too, with 0 more. Then collect the players with 0 and with 1 loss and sort them."],
  [[[[4, 2], [2, 9], [4, 9], [7, 1]]], [[[1, 2], [2, 1]]]], ["4 and 7 never lost. 1 and 2 lost once, 9 twice.", "Both lost once."],
  lambda: [[[[1, 2]]], [[[2, 1], [2, 1]]], [[[1, 2], [3, 2], [4, 2]]]] + [[[random.sample(range(1, m), 2) for _ in range(n)]] for n, m in ((3, 6), (5, 7), (8, 10), (15, 20), (60, 50), (80, 30), (5000, 6000))],
  ["1 <= len(matches) <= 100000"], "O(n log n)", "O(n)")

E("rectangle-overlap", "posters-touching-check", "Do the Posters Overlap?", "others", "number-theory",
  "Each poster is a list `[x1, y1, x2, y2]` with its lower left and its upper right corner. Two posters overlap if their common area is larger than 0. Touching only at an edge or corner is no overlap. Return True if the two posters overlap.",
  '''
def f(a, b):
    # The common part must have a width and a height above 0.
    width = min(a[2], b[2]) - max(a[0], b[0])
    height = min(a[3], b[3]) - max(a[1], b[1])
    return width > 0 and height > 0''', '''
def f(a, b):
    apart = a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]
    return not apart''',
  [(("width > 0 and height > 0", "width >= 0 and height >= 0"), "off_by_one"), (("width > 0 and height > 0", "width * height > 0"), "misread")],
  ["When do two posters certainly not overlap?", "If one is completely to the left of, right of, above or below the other.", "The common part goes from the larger left side to the smaller right side. Do the same for the height. Both must be larger than 0."],
  [[[0, 0, 4, 4], [2, 1, 6, 3]], [[0, 0, 2, 2], [2, 0, 5, 2]]], ["They share 2 by 2.", "They only touch at x = 2."],
  lambda: [[[0, 0, 1, 1], [1, 1, 2, 2]], [[0, 0, 9, 9], [3, 3, 4, 4]], [[0, 0, 1, 1], [5, 5, 6, 6]], [[-3, -3, 0, 0], [-1, -1, 2, 2]]] + [[(lambda x, w, y, h: [x, y, x + w, y + h])(r(-9, 9), r(1, 9), r(-9, 9), r(1, 9)) for _ in range(2)] for _ in range(9)],
  ["x1 < x2 and y1 < y2 for both"], "O(1)", "O(1)")

def middle_swap(n, m):
    a = r(1, n - 2)
    return [ints(n, 1, 99), a, r(a, n - 2), ints(m, 100, 199)]

E("merge-in-between-linked-lists", "swap-train-wagons", "Swap Some Wagons", "linked-list", "rewire-links",
  "A train is a linked list, and its wagons have the places 0, 1, 2 and so on. Take out the wagons from place `a` to place `b`, both included, and put the second train in the gap. Return the first wagon of the new train. The first and the last wagon of the old train always stay.",
  '''
def f(train, a, b, other):
    before = train
    for _ in range(a - 1):
        before = before.next
    after = before
    # From a - 1 to b + 1 it is b - a + 2 steps.
    for _ in range(b - a + 2):
        after = after.next
    before.next = other
    while other.next:
        other = other.next
    other.next = after
    return train''', '''
def f(train, a, b, other):
    def values(node):
        out = []
        while node:
            out.append(node.val)
            node = node.next
        return out
    row = values(train)
    row[a:b + 1] = values(other)
    head = None
    for value in reversed(row):
        head = ListNode(value, head)
    return head''',
  [(("range(b - a + 2)", "range(b - a + 1)"), "off_by_one"), (("range(a - 1)", "range(a)"), "off_by_one")],
  ["Which two wagons of the old train get a new neighbour?", "The one before place a and the one after place b.", "Walk to place a - 1 and to place b + 1. Link the first one to the start of the second train. Walk to its end and link it to the wagon after the gap."],
  [[[5, 8, 2, 9, 4], 1, 2, [70, 71, 72]], [[1, 2, 3], 1, 1, [6]]], ["8 and 2 leave.", "Only 2 is replaced."],
  lambda: [middle_swap(n, m) for n, m in ((3, 1), (3, 4), (4, 2), (5, 1), (6, 3), (8, 8), (12, 5), (40, 9), (90, 50), (5000, 4000))],
  ["3 <= length of the train <= 10000", "1 <= a <= b < length - 1"], "O(n + m)", "O(1)", kinds=["list", None, None, "list"], nodes_out=True)

E("minimum-increment-to-make-array-unique", "no-two-same-prices", "No Two Equal Prices", "greedy", "sort-then-pick",
  "In a shop no two things may cost the same. In one step you raise one price by 1. Return the smallest number of steps until all prices are different.",
  '''
def f(prices):
    steps = 0
    lowest_free = -inf
    for price in sorted(prices):
        # Every price below this value is taken or no longer needed.
        final = max(price, lowest_free)
        steps += final - price
        lowest_free = final + 1
    return steps''', '''
def f(prices):
    taken, steps = set(), 0
    for price in prices:
        while price in taken:
            price += 1
            steps += 1
        taken.add(price)
    return steps''',
  [(("sorted(prices)", "prices"), "wrong_order"), '''
def f(prices):
    return len(prices) - len(set(prices))'''],
  ["If you look at the prices from low to high, what must be true for the next one?", "It must be larger than the last final price.", "Sort the prices. Each one becomes at least one more than the final price before it. Add up how far each price had to go."],
  [[[4, 7, 4, 4, 5]], [[3, 1]]], ["4, 5, 6 and 7 are taken, so the last one goes to 8: the sum grows from 24 to 30.", "They are different already."],
  lambda: [[[1]], [[1, 1]], [[1, 1, 1]], [[3, 2, 1, 2, 1, 7]], [[0, 0, 5, 5]]] + [[ints(n, 0, m)] for n, m in ((5, 4), (9, 6), (20, 15), (60, 40))] + [[ints(9000, 0, 9000)]],
  ["1 <= len(prices) <= 100000", "0 <= prices[i] <= 100000"], "O(n log n)", "O(n)")

E("number-of-steps-to-reduce-a-number-in-binary-representation-to-one", "binary-walk-to-one", "The Long Way to One", "others", "bit-tricks",
  "A large positive number is given as a binary text without zeros in front. As long as it is not 1: if it is even, divide it by 2, if it is odd, add 1. Return the number of steps until it is 1.",
  '''
def f(bits):
    steps = carry = 0
    # Go from the last bit to the second one. The first bit is always 1.
    for bit in reversed(bits[1:]):
        if int(bit) + carry == 1:
            # Odd: add 1 and then divide.
            steps += 2
            carry = 1
        else:
            steps += 1
    return steps + carry''', '''
def f(bits):
    number, steps = int(bits, 2), 0
    while number != 1:
        number = number // 2 if number % 2 == 0 else number + 1
        steps += 1
    return steps''',
  [(("return steps + carry", "return steps"), "off_by_one"), (("            carry = 1\n", ""), "pointer_not_moved")],
  ["What do the two steps do to the last bit?", "An even number loses its last 0. An odd one gets a carry first.", "Walk from the right and keep a carry. If bit plus carry is 1, the number is odd: two steps, and the carry becomes 1. Otherwise one step. If a carry is left at the first bit, one more step is needed."],
  [["1010"], ["1"]], ["10, 5, 6, 3, 4, 2, 1.", "Nothing to do."],
  lambda: [["10"], ["11"], ["100"], ["111"], ["101"], ["1111"], ["10000"]] + [["1" + word(n, "01")] for n in (5, 9, 20, 60, 499)],
  ["1 <= len(bits) <= 500"], "O(n)", "O(1)")

E("letter-tile-possibilities", "scrabble-tile-rows", "Rows of Letter Tiles", "backtracking", "arrangements",
  "Each tile shows one capital letter. Choose at least one tile and lay the chosen tiles in a row. Return how many different texts are possible. Tiles with the same letter look the same.",
  '''
def f(tiles):
    count = Counter(tiles)
    def rows():
        total = 0
        # Try every different letter, not every tile.
        for letter in count:
            if count[letter]:
                count[letter] -= 1
                total += 1 + rows()
                count[letter] += 1
        return total
    return rows()''', '''
def f(tiles):
    return len({p for size in range(1, len(tiles) + 1) for p in permutations(tiles, size)})''',
  [(("total += 1 + rows()", "total += rows()"), "misread"), (("                count[letter] += 1\n", ""), "changed_while_looping")],
  ["How do you avoid counting the same text twice?", "At each place, try each different letter only once.", "Keep a count for every letter. For the next place take each letter that is left: this gives one new text and all texts that go on from it. Put the letter back afterwards."],
  [["XYX"], ["Z"]], ["X, Y, XX, XY, YX, XXY, XYX and YXX.", "Only Z."],
  lambda: [["AA"], ["AB"], ["AAA"], ["ABC"], ["AAAA"], ["AABB"], ["ABCD"], ["AAABBC"], ["ABCDE"], ["AAAAAAB"], ["ABCDEFG"], ["AABBCCD"]],
  ["1 <= len(tiles) <= 7"], "O(number of texts)", "O(n)")

E("reveal-cards-in-increasing-order", "magic-card-deck", "The Magic Card Trick", "others", "simulation",
  "You want to show this trick: turn over the top card and put it away, then move the next card under the pile. Repeat both steps until all cards are away. The cards should come out from small to large. All cards are different. Return the order in which the pile must lie at the start, the top card first.",
  '''
def f(cards):
    places = deque(range(len(cards)))
    pile = [0] * len(cards)
    for card in sorted(cards):
        # The next card comes from this place.
        pile[places.popleft()] = card
        if places:
            places.append(places.popleft())
    return pile''', '''
def f(cards):
    pile = deque()
    for card in sorted(cards, reverse=True):
        # Play the trick backwards.
        if pile:
            pile.appendleft(pile.pop())
        pile.appendleft(card)
    return list(pile)''',
  [(("            places.append(places.popleft())", "            places.append(places.pop())"), "misread"), (("sorted(cards)", "cards"), "wrong_order")],
  ["Play the trick with numbered places instead of cards. In which order are the places opened?", "Then the smallest card belongs to the first opened place, and so on.", "Put the places into a queue. Take the first one off for the next smallest card, and move the following one to the back. Repeat until all cards are placed."],
  [[[6, 2, 9, 4]], [[5]]], ["2 comes out, 6 goes under, 4 comes out, 9 goes under, 6 comes out, then 9.", "Only one card."],
  lambda: [[[1, 2]], [[2, 1]], [[1, 2, 3]], [[3, 1, 2]]] + [[random.sample(range(1, 9 * n), n)] for n in (5, 6, 7, 11, 30, 90, 1000)],
  ["1 <= len(cards) <= 1000", "All cards are different"], "O(n log n)", "O(n)")

E("special-array-with-x-elements-greater-than-or-equal-x", "club-of-x-friends", "The Special Number", "binary-search", "search-the-answer",
  "A list is special if there is a number `x` such that exactly x of its numbers are at least x. This x does not have to be in the list. Return x, or -1 if there is none. There is never more than one.",
  '''
def f(numbers):
    low, high = 0, len(numbers)
    while low <= high:
        x = (low + high) // 2
        count = sum(number >= x for number in numbers)
        if count == x:
            return x
        # If x grows, the count can only fall.
        if count > x:
            low = x + 1
        else:
            high = x - 1
    return -1''', '''
def f(numbers):
    return next((x for x in range(len(numbers) + 1) if sum(n >= x for n in numbers) == x), -1)''',
  [(("number >= x", "number > x"), "off_by_one"), '''
def f(numbers):
    return next((x for x in numbers if sum(n >= x for n in numbers) == x), -1)'''],
  ["Which values can x have?", "0 to the length of the list, because x is also a count.", "Try every x from 0 to n and count the numbers that are at least x. It can be faster with a binary search, because a larger x never has a larger count."],
  [[[1, 6, 4, 0, 8]], [[2, 2, 2]]], ["6, 4 and 8 are at least 3.", "3 numbers are at least 2, but none is at least 3."],
  lambda: [[[0]], [[1]], [[5]], [[0, 0]], [[3, 5]], [[0, 4, 3, 0, 4]], [[3, 6, 7, 7, 0]]] + [[ints(n, 0, m)] for n, m in ((5, 6), (9, 12), (30, 40), (100, 200), (100, 90))],
  ["1 <= len(numbers) <= 100", "0 <= numbers[i] <= 1000"], "O(n log n)", "O(1)")

E("sum-of-beauty-of-all-substrings", "uneven-letter-score", "The Uneven Score", "hashing", "counting",
  "Take a piece of a text and count its letters. Its score is the count of the most frequent letter minus the count of the least frequent letter that appears in it. Return the sum of the scores of all pieces of `text` without gaps.",
  '''
def f(text):
    total = 0
    for start in range(len(text)):
        count = Counter()
        # Let the piece grow by one letter at a time.
        for letter in text[start:]:
            count[letter] += 1
            total += max(count.values()) - min(count.values())
    return total''', '''
def f(text):
    def score(part):
        counts = [part.count(c) for c in set(part)]
        return max(counts) - min(counts)
    return sum(score(text[i:j]) for i in range(len(text)) for j in range(i + 1, len(text) + 1))''',
  [(("        count = Counter()\n", "        count = Counter(text)\n"), "misread"), (("min(count.values())", "1"), "misread")],
  ["How many pieces start at the same place?", "Many, and each is one letter longer than the last. So go on counting instead of starting again.", "For each start keep one counter and add letter after letter. After each letter add the difference between the largest and the smallest count."],
  [["aabb"], ["abc"]], ["Only aab and abb have a score of 1. aabb is even.", "Every letter appears once."],
  lambda: [["a"], ["aa"], ["aab"], ["aabcb"], ["abab"]] + [[word(n, "abc")] for n in (6, 9, 15, 30, 60)] + [[word(300, "abcdef")]],
  ["1 <= len(text) <= 500, only lower-case letters"], "O(n * n)", "O(1)")

# ---------------------------------------------------------------- 14
E("find-numbers-with-even-number-of-digits", "even-length-numbers", "Numbers with an Even Length", "arrays", "one-pass",
  "Return how many of the positive `numbers` have an even number of digits, like 42 or 7310.",
  '''
def f(numbers):
    return sum(len(str(number)) % 2 == 0 for number in numbers)''', '''
def f(numbers):
    found = 0
    for number in numbers:
        digits = 0
        while number:
            number //= 10
            digits += 1
        found += digits % 2 == 0
    return found''',
  [(("len(str(number)) % 2 == 0", "number % 2 == 0"), "misread")],
  ["Is it about even numbers or about an even number of digits?", "About the length of the number when you write it down.", "Turn every number into a text and look at its length. Or divide by 10 until nothing is left and count the steps."],
  [[[35, 7, 1204, 868]], [[2, 100]]], ["35 has two digits and 1204 has four.", "One digit and three digits."],
  lambda: [[[1]], [[10]], [[9, 10, 99, 100]], [[100000]], [[2, 4, 6]]] + [[ints(n, 1, m)] for n, m in ((4, 200), (7, 5000), (15, 100000), (60, 2000), (500, 100000))],
  ["1 <= len(numbers) <= 500", "1 <= numbers[i] <= 100000"], "O(n)", "O(1)")

def falling(n, m, a, b):
    g = sorted(ints(n * m, a, b), reverse=True)
    rows = [g[i * m:i * m + m] for i in range(n)]
    return rows if n < 3 else [list(x) for x in zip(*[sorted(c, reverse=True) for c in zip(*[sorted(ints(m, a, b), reverse=True) for _ in range(n)])])]

E("count-negative-numbers-in-a-sorted-matrix", "frozen-corner-map", "The Frozen Corner", "two-pointers", "opposite-ends",
  "A map of temperatures is a grid. The values never rise from left to right in a row, and never rise from top to bottom in a column. Return how many values are below 0. Try to do it without looking at every value.",
  '''
def f(grid):
    cold = 0
    column = len(grid[0]) - 1
    for row in grid:
        # Further down, the first negative value can only move to the left.
        while column >= 0 and row[column] < 0:
            column -= 1
        cold += len(row) - 1 - column
    return cold''', '''
def f(grid):
    return sum(value < 0 for row in grid for value in row)''',
  [(("row[column] < 0", "row[column] <= 0"), "off_by_one"), (("while column >= 0 and row[column] < 0", "if column >= 0 and row[column] < 0"), "wrong_loop")],
  ["All negative values of a row stand together. Where?", "At the right end.", "Start in the top right corner and move left while the value is negative. Everything to the right of this place is negative. In the next row go on from the same column."],
  [[[[6, 3, -1], [4, 0, -2], [-3, -3, -5]]], [[[5, 2], [1, 0]]]], ["One, one and three values.", "Nothing is below 0."],
  lambda: [[[[-1]]], [[[0]]], [[[1, -1], [-1, -1]]], [[[3, 2], [1, 0]]]] + [[falling(n, m, -9, 9)] for n, m in ((2, 5), (3, 3), (4, 4), (5, 7), (9, 5), (30, 20), (100, 100))],
  ["1 <= rows, columns <= 100"], "O(rows + columns)", "O(1)")

E("replace-elements-with-greatest-element-on-right-side", "tallest-behind-me", "The Tallest Behind Me", "arrays", "prefix-sum",
  "People stand in a row and look to the right. Replace each height by the largest height that stands somewhere to its right. The last one becomes -1. Return the new list.",
  '''
def f(heights):
    result = heights[:]
    tallest = -1
    for i in range(len(heights) - 1, -1, -1):
        # First write the old maximum, then take the own height into account.
        result[i] = tallest
        tallest = max(tallest, heights[i])
    return result''', '''
def f(heights):
    return [max(heights[i + 1:], default=-1) for i in range(len(heights))]''',
  [(("        result[i] = tallest\n        tallest = max(tallest, heights[i])", "        tallest = max(tallest, heights[i])\n        result[i] = tallest"), "wrong_order"), '''
def f(heights):
    return heights[1:] + [-1]'''],
  ["From which side is it easy to know the largest value so far?", "From the right.", "Walk from the last place to the first and carry the largest height. Write it into the place first, then compare it with the height that stood there."],
  [[[12, 18, 9, 15, 3]], [[7]]], ["15 is the largest value to the right of 18 and 9.", "Nobody stands to the right."],
  lambda: [[[1, 2]], [[2, 1]], [[3, 3, 3]], [[1, 2, 3, 4]], [[4, 3, 2, 1]]] + [[ints(n, 1, 99)] for n in (4, 7, 15, 60)] + [[ints(12000, 1, 10**5)]],
  ["1 <= len(heights) <= 20000", "1 <= heights[i] <= 100000"], "O(n)", "O(n)")

E("most-common-word", "favourite-word-letter", "The Favourite Word", "hashing", "counting",
  "Find the word that appears most often in `text` and is not in the list `banned`. Upper and lower case do not matter, and only letters belong to words: every other character separates them. The banned words are in lower case. Return the word in lower case. There is always exactly one answer.",
  '''
def f(text, banned):
    # Everything that is no letter becomes a space.
    clean = "".join(c.lower() if c.isalpha() else " " for c in text)
    count = Counter(word for word in clean.split() if word not in banned)
    return max(count, key=count.get)''', '''
def f(text, banned):
    words = [w.lower() for w in re.findall("[A-Za-z]+", text)]
    return max((w for w in words if w not in banned), key=words.count)''',
  [((" if word not in banned", ""), "misread"), '''
def f(text, banned):
    count = Counter(word for word in text.lower().split() if word not in banned)
    return max(count, key=count.get)'''],
  ["Why is splitting at the spaces not enough?", "Because of commas, dots and words like tea,tea.", "Turn all characters that are no letters into spaces and write everything in lower case. Then split, leave out the banned words and count."],
  [["Tea, please! The tea is hot, the milk is cold.", ["the", "is"]], ["Go.go", []]], ["tea appears twice. the and is are banned.", "The dot separates two words."],
  lambda: [["a", []], ["a b b", []], ["b b a", ["b"]], ["A,a,B", []], ["x y x!Y y;", []], ["one two two three three three", ["three"]]] + [["".join(w + random.choice([" ", ", ", "! ", ";"]) for w in random.sample(["Ab"] * k + ["cd"] * (k + 1) + ["AB"] * 2 + ["e"] * (k + 5) + ["f"], 3 * k + 9)), ["e"]] for k in (2, 3, 5, 9, 60)],
  ["1 <= len(text) <= 1000", "0 <= len(banned) <= 100"], "O(n)", "O(n)")

E("distribute-candies", "half-the-sweets", "Half of the Sweets", "hashing", "hash-lookup",
  "You have an even number of sweets, and `sweets` holds the kind of each one. Your doctor allows you to eat only half of them. Return the largest number of different kinds that you can eat.",
  '''
def f(sweets):
    kinds = len(set(sweets))
    # You cannot eat more kinds than sweets.
    return min(kinds, len(sweets) // 2)''', '''
def f(sweets):
    eaten = []
    for sweet in sorted(sweets):
        if len(eaten) < len(sweets) // 2 and (not eaten or eaten[-1] != sweet):
            eaten.append(sweet)
    return len(eaten)''',
  [(("min(kinds, len(sweets) // 2)", "kinds"), "misread"), (("min(kinds, len(sweets) // 2)", "len(sweets) // 2"), "misread")],
  ["Which two limits are there?", "The number of kinds and the number of sweets you may eat.", "Count the different kinds with a set. The answer is the smaller of this number and half of the sweets."],
  [[[4, 4, 4, 9, 4, 4]], [[1, 2, 3, 4]]], ["Three sweets, but only two kinds.", "Two sweets, two kinds."],
  lambda: [[[1, 1]], [[1, 2]], [[1, 1, 2, 3]], [[5, 5, 5, 5]]] + [[ints(n, 1, m)] for n, m in ((6, 4), (8, 20), (20, 6), (60, 100), (90, 9), (9000, 5000))],
  ["2 <= len(sweets) <= 10000, an even number"], "O(n)", "O(n)")

E("sort-the-people", "team-photo-line-up", "Line Up for the Photo", "greedy", "sort-then-pick",
  "`names[i]` is `heights[i]` centimetres tall, and all heights are different. Return the names from the tallest to the smallest person.",
  '''
def f(names, heights):
    people = sorted(zip(heights, names), reverse=True)
    return [name for _, name in people]''', '''
def f(names, heights):
    who = dict(zip(heights, names))
    return [who[height] for height in range(max(heights), 0, -1) if height in who]''',
  [((", reverse=True", ""), "wrong_order"), (("sorted(zip(heights, names), reverse=True)", "sorted(zip(names, heights), reverse=True)") , "misread")],
  ["How do you keep each name with its height while sorting?", "Make pairs of height and name.", "Join both lists with zip, with the height first. Sort the pairs from large to small and take the names out again."],
  [[["Ravi", "Mia", "Tom"], [171, 180, 165]], [["Al"], [150]]], ["Mia is the tallest, Tom the smallest.", "Only one person."],
  lambda: [[["a", "b"], [1, 2]], [["a", "b"], [2, 1]], [["x", "x", "y"], [5, 9, 7]]] + [[words(n, 4, "abcd"), random.sample(range(100, 100 + 9 * n), n)] for n in (3, 4, 6, 9, 20, 60, 900)],
  ["1 <= len(names) == len(heights) <= 1000", "All heights are different"], "O(n log n)", "O(n)")

E("sum-of-root-to-leaf-binary-numbers", "binary-paths-in-tree", "Binary Numbers in the Tree", "trees", "tree-depth-first",
  "Every node of a binary tree holds 0 or 1. Each way from the root down to a leaf spells a binary number, the root first. Return the sum of all these numbers.",
  '''
def f(root):
    def add(node, number):
        if not node:
            return 0
        # Moving one bit to the left makes room for the new bit.
        number = number * 2 + node.val
        if not node.left and not node.right:
            return number
        return add(node.left, number) + add(node.right, number)
    return add(root, 0)''', '''
def f(root):
    total, stack = 0, [(root, "")]
    while stack:
        node, text = stack.pop()
        text += str(node.val)
        children = [c for c in (node.left, node.right) if c]
        if not children:
            total += int(text, 2)
        stack += [(c, text) for c in children]
    return total''',
  [(("        if not node:\n            return 0\n", "        if not node:\n            return number\n"), "missed_empty"), (("number * 2 + node.val", "number * 10 + node.val"), "misread")],
  ["If the number so far is 5 and the next bit is 1, what is the new number?", "5 * 2 + 1.", "Walk down and carry the number. At each node double it and add the bit. At a leaf the number is complete, so return it. Otherwise add the results of both sides."],
  [[[1, 0, 1, 1, None, 0]], [[0, 1]]], ["101 is 5 and 110 is 6.", "01 is 1."],
  lambda: [[[0]], [[1]], [[1, 1]], [[1, None, 0]], [[1, 0, 1, 0, 1, 0, 1]]] + [[tree(n, 0, 1)] for n in (5, 8, 14, 40, 300)],
  ["1 <= number of nodes <= 1000"], "O(n)", "O(height)", kinds=T)

E("shortest-common-supersequence", "two-songs-one-tape", "Both Words in One", "dynamic-programming", "two-text-dp",
  "Find the shortest text that contains both `a` and `b`, where the letters of each word appear in order but may have others in between. There can be several shortest texts, so return the one that comes first in the alphabet.",
  '''
def f(a, b):
    n, m = len(a), len(b)
    # size[i][j] is the length of the shortest text for a[i:] and b[j:].
    size = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if i == n or j == m:
                size[i][j] = n - i + m - j
            elif a[i] == b[j]:
                size[i][j] = 1 + size[i + 1][j + 1]
            else:
                size[i][j] = 1 + min(size[i + 1][j], size[i][j + 1])
    text, i, j = "", 0, 0
    while i < n and j < m:
        if a[i] == b[j]:
            text, i, j = text + a[i], i + 1, j + 1
        # Both choices can be equally short. Then the smaller letter wins.
        elif (size[i + 1][j], a[i]) < (size[i][j + 1], b[j]):
            text, i = text + a[i], i + 1
        else:
            text, j = text + b[j], j + 1
    return text + a[i:] + b[j:]''', '''
def f(a, b):
    level = {(0, 0): ""}
    while (len(a), len(b)) not in level:
        new = {}
        for (i, j), text in level.items():
            for c in {*a[i:i + 1], *b[j:j + 1]}:
                key = (i + (a[i:i + 1] == c), j + (b[j:j + 1] == c))
                if key not in new or text + c < new[key]:
                    new[key] = text + c
        level = new
    return level[len(a), len(b)]''',
  [(("text + a[i:] + b[j:]", "text"), "missed_empty"), (("(size[i + 1][j], a[i]) < (size[i][j + 1], b[j])", "size[i + 1][j] <= size[i][j + 1]"), "misread")],
  ["Which letters can both words share?", "Those of a longest common part. Everything else must be written once.", "Fill a table with the shortest length for every pair of word ends. Then build the text from the front: a common letter is written once, otherwise take the choice with the shorter rest, and in a tie the smaller letter."],
  [["cart", "art"], ["ab", "ba"]], ["art is inside cart.", "aba and bab are equally short, and aba comes first."],
  lambda: [["a", "a"], ["a", "b"], ["b", "a"], ["abc", "bca"], ["abac", "cab"], ["aaa", "bb"]] + [[word(n, "abc"), word(m, "abc")] for n, m in ((5, 4), (7, 8), (12, 10), (25, 20), (60, 50))] + [[word(350, "abcd"), word(300, "abcd")]],
  ["1 <= len(a), len(b) <= 1000"], "O(n * m)", "O(n * m)")

E("count-good-numbers", "bank-safe-codes", "Codes for the Safe", "others", "fast-power",
  "A code has `n` digits, and it may start with 0. The places count from 0. On every even place there must be an even digit: 0, 2, 4, 6 or 8. On every odd place there must be 2, 3, 5 or 7. Return the number of possible codes modulo 1000000007. `n` can be very large.",
  '''
def f(n):
    mod = 1000000007
    def power(base, times):
        result = 1
        while times:
            if times & 1:
                result = result * base % mod
            # Squaring halves the work in every step.
            base = base * base % mod
            times >>= 1
        return result
    return power(5, (n + 1) // 2) * power(4, n // 2) % mod''', '''
def f(n):
    return pow(5, (n + 1) // 2, 10**9 + 7) * pow(4, n // 2, 10**9 + 7) % (10**9 + 7)''',
  [(("(n + 1) // 2", "n // 2"), "off_by_one"), (("power(5, (n + 1) // 2) * power(4, n // 2)", "power(4, (n + 1) // 2) * power(5, n // 2)"), "misread")],
  ["How many choices does each place have?", "5 on the even places and 4 on the odd ones. Multiply them all.", "There are (n + 1) // 2 even places and n // 2 odd places. The answer is 5 to the first power times 4 to the second. Use fast powers: square the base and halve the exponent."],
  [[3], [2]], ["5 * 4 * 5.", "5 * 4."],
  lambda: [[1], [4], [5], [10], [50], [51], [1000], [10**9], [10**15], [r(10**6, 10**12)], [806166225460393]],
  ["1 <= n <= 1000000000000000"], "O(log n)", "O(1)")

E("convert-1d-array-into-2d-array", "stickers-on-pages", "Stickers in an Album", "arrays", "matrix-walk",
  "Put the `stickers` in their order into an album with `m` rows and `n` columns, row by row. All stickers must be used and no place may stay empty. If that is not possible, return an empty list, otherwise the grid.",
  '''
def f(stickers, m, n):
    if len(stickers) != m * n:
        return []
    return [stickers[i * n:(i + 1) * n] for i in range(m)]''', '''
def f(stickers, m, n):
    if len(stickers) != m * n:
        return []
    return [[stickers[i * n + j] for j in range(n)] for i in range(m)]''',
  [(("    if len(stickers) != m * n:\n        return []\n", ""), "missed_empty"), (("stickers[i * n:(i + 1) * n]", "stickers[i::m]"), "misread")],
  ["When do the stickers fit exactly?", "If their number is m * n.", "Check the number first. Then row i holds the stickers from i * n to (i + 1) * n."],
  [[[5, 8, 2, 9, 1, 7], 2, 3], [[1, 2, 3], 2, 2]], ["Two rows with three stickers each.", "One place would stay empty."],
  lambda: [[[1], 1, 1], [[1, 2], 1, 2], [[1, 2], 2, 1], [[1, 2], 1, 1], [[3, 3, 3, 3], 2, 2]] + [[ints(k, 1, 99), m, n] for k, m, n in ((12, 3, 4), (12, 4, 3), (15, 4, 4), (30, 5, 6), (2000, 40, 50))],
  ["1 <= len(stickers) <= 50000", "1 <= m, n <= 40000"], "O(m * n)", "O(m * n)")

E("keep-multiplying-found-values-by-two", "doubling-lucky-ticket", "Double While You Find It", "hashing", "hash-lookup",
  "Start with the number `start`. As long as the current number is in the list `tickets`, double it. Return the first number that is not in the list.",
  '''
def f(tickets, start):
    known = set(tickets)
    while start in known:
        start *= 2
    return start''', '''
def f(tickets, start):
    for ticket in sorted(tickets):
        if ticket == start:
            start *= 2
    return start''',
  [(("while start in known", "if start in known"), "wrong_loop"), '''
def f(tickets, start):
    for ticket in tickets:
        if ticket == start:
            start *= 2
    return start'''],
  ["What do you ask again and again?", "Is this number in the list? A set answers it in one step.", "Put the list into a set. While the number is in the set, double it."],
  [[[12, 3, 7, 6], 3], [[5, 9], 2]], ["3, 6 and 12 are there, 24 is not.", "2 is not in the list."],
  lambda: [[[1], 1], [[2], 1], [[1, 2, 4, 8], 1], [[8, 4, 2, 1], 1], [[1, 4], 1]] + [[random.sample([1, 2, 4, 8, 16, 32, 3, 6, 12, 5, 10, 7], k), random.choice([1, 2, 3, 5])] for k in (4, 6, 8, 10, 12)] + [[ints(900, 1, 1000), 1]],
  ["1 <= len(tickets) <= 1000", "1 <= tickets[i], start <= 1000"], "O(n)", "O(n)")

def different(n): return (lambda t, v: [None if x is None else v.pop() for x in t])(tree(n), random.sample(range(1, 9 * n), n))

E("smallest-subtree-with-all-the-deepest-nodes", "meet-below-the-deepest", "Above All the Deepest Leaves", "trees", "tree-depth-first",
  "All numbers in a binary tree are different. Look at the nodes on the lowest level. Find the smallest part of the tree, a node with everything below it, that contains all of them. Return its root node.",
  '''
def f(root):
    def look(node):
        # Returns the depth below this node and the answer for this part.
        if not node:
            return 0, None
        left, a = look(node.left)
        right, b = look(node.right)
        if left == right:
            return left + 1, node
        return (left + 1, a) if left > right else (right + 1, b)
    return look(root)[1]''', '''
def f(root):
    parent, level = {id(root): None}, [root]
    while True:
        below = []
        for node in level:
            for child in (node.left, node.right):
                if child:
                    parent[id(child)] = node
                    below.append(child)
        if not below:
            break
        level = below
    group = {id(node): node for node in level}
    while len(group) > 1:
        group = {id(parent[i]): parent[i] for i in group}
    return next(iter(group.values()))''',
  [(("(left + 1, a) if left > right else (right + 1, b)", "(left + 1, a) if left < right else (right + 1, b)"), "misread"), (("            return left + 1, node\n        return", "            return left + 1, a or node\n        return"), "misread")],
  ["What do you need to know about the left and the right side of a node?", "How deep each side goes, and the answer in it.", "Let the function return two things: the depth and the answer. If both sides are equally deep, the node itself is the answer. Otherwise take over the answer of the deeper side."],
  [[[6, 2, 9, 1, 4, None, None, None, None, 3, 5]], [[7, 8]]], ["3 and 5 are the deepest, and 4 is right above them.", "8 alone is the deepest."],
  lambda: [[[1]], [[1, 2, 3]], [[1, None, 2]], [[1, 2, 3, 4, None, 5]], [[1, 2, 3, 4, 5]]] + [[different(n)] for n in (5, 7, 10, 16, 40, 400)],
  ["1 <= number of nodes <= 500"], "O(n)", "O(height)", kinds=T, nodes_out=True)

E("maximum-product-of-splitted-binary-tree", "cut-one-tree-branch", "One Cut, Best Product", "trees", "tree-depth-first",
  "Remove exactly one link of a binary tree, so that it falls into two trees. Add up the numbers of each tree and multiply both sums. Return the largest possible product modulo 1000000007. Compare the real products, not the ones after modulo.",
  '''
def f(root):
    sums = []
    def add(node):
        if not node:
            return 0
        total = node.val + add(node.left) + add(node.right)
        sums.append(total)
        return total
    whole = add(root)
    # Each node with everything below it can be one of the two trees.
    return max(part * (whole - part) for part in sums) % 1000000007''', '''
def f(root):
    nodes, i = [(root, -1)], 0
    while i < len(nodes):
        nodes += [(c, i) for c in (nodes[i][0].left, nodes[i][0].right) if c]
        i += 1
    total = [n.val for n, _ in nodes]
    for i in range(len(nodes) - 1, 0, -1):
        total[nodes[i][1]] += total[i]
    # The best cut is the one closest to half.
    part = min(total[1:], key=lambda t: abs(total[0] - 2 * t))
    return part * (total[0] - part) % (10**9 + 7)''',
  [(("max(part * (whole - part) for part in sums) % 1000000007", "max(part * (whole - part) % 1000000007 for part in sums)"), "misread"), (("node.val + add(node.left) + add(node.right)", "node.val + max(add(node.left), add(node.right))"), "misread")],
  ["If you cut above a node, what are the two sums?", "The sum below this node, and the total minus this sum.", "Work out the sum of every part of the tree in one walk and store it. The whole sum minus a part gives the other tree. Take the largest product, and use modulo only at the end."],
  [[[2, 5, 4, 1, 3]], [[1, None, 8]]], ["Cut above 5: 9 * 6.", "Only one cut is possible."],
  lambda: [[[1, 1]], [[1, 2, 3, 4, 5, 6]], [[1, None, 2, 3, 4]], [[2, 3, 9, 10, 7, 8, 6]]] + [[tree(n, 1, 50)] for n in (5, 8, 14, 40)] + [[tree(n, 5000, 10000)] for n in (60, 400, 1500)],
  ["2 <= number of nodes <= 50000", "1 <= value <= 10000"], "O(n)", "O(n)", kinds=T)

E("minimum-number-of-swaps-to-make-the-string-balanced", "swap-the-brackets-right", "Swap the Brackets Right", "greedy", "sort-then-pick",
  "`text` has equally many `[` and `]`. In one step you may swap any two characters. Return the smallest number of steps until the brackets are correct: none closes before it was opened.",
  '''
def f(text):
    missing = depth = 0
    for c in text:
        depth += 1 if c == "[" else -1
        missing = max(missing, -depth)
    # Each swap repairs two brackets that close too early.
    return (missing + 1) // 2''', '''
def f(text):
    chars, swaps, depth = list(text), 0, 0
    for i in range(len(chars)):
        if chars[i] == "[":
            depth += 1
        elif depth:
            depth -= 1
        else:
            j = len(chars) - 1 - chars[::-1].index("[")
            chars[i], chars[j] = chars[j], chars[i]
            swaps += 1
            depth = 1
    return swaps''',
  [(("(missing + 1) // 2", "missing"), "misread"), (("(missing + 1) // 2", "missing // 2"), "off_by_one")],
  ["What is left if you remove all pairs that already fit?", "Something like ]]][[[.", "Walk through the text and measure how far the closing brackets run ahead at most. One swap of an early closing bracket with a late opening one repairs two of them. So divide by 2 and round up."],
  [["]][["], ["[][]"]], ["Swap the first and the last one: [][].", "It is correct already."],
  lambda: [["[]"], ["]["], ["]]][[["], ["[]][][" ], ["]][][["]] + [["".join(random.sample("[" * n + "]" * n, 2 * n))] for n in (3, 5, 8, 20, 45, 9000)],
  ["2 <= len(text) <= 1000000, an even number"], "O(n)", "O(1)")

E("substrings-of-size-three-with-distinct-characters", "three-different-beads", "Three Different Beads", "sliding-window", "fixed-window",
  "Beads hang on a string, one letter per colour. Return the number of places where three beads in a row all have different colours.",
  '''
def f(beads):
    good = 0
    for i in range(len(beads) - 2):
        a, b, c = beads[i:i + 3]
        if a != b and b != c and a != c:
            good += 1
    return good''', '''
def f(beads):
    return sum(len(set(three)) == 3 for three in zip(beads, beads[1:], beads[2:]))''',
  [((" and a != c", ""), "misread"), (("len(beads) - 2", "len(beads) - 3"), "off_by_one")],
  ["How many groups of three neighbours are there?", "len - 2. Check each one.", "Slide over the text with three letters at a time. Count the group if no two of the letters are equal. Do not forget to compare the first with the third."],
  [["rgbbgr"], ["xyx"]], ["rgb and bgr.", "The first and the third are equal."],
  lambda: [["a"], ["ab"], ["abc"], ["aaa"], ["aab"], ["abcabc"]] + [[word(n, "abcd")] for n in (6, 10, 25, 60, 100)],
  ["1 <= len(beads) <= 100"], "O(n)", "O(1)")

E("maximum-score-from-removing-substrings", "pop-the-letter-pairs", "Pop the Pairs", "stack", "matching-stack",
  "In a text of small letters you can remove the pair `ab` for `x` points or the pair `ba` for `y` points, as often as you like. After each removal the rest moves together, and new pairs can appear. Return the largest number of points you can get.",
  '''
def f(text, x, y):
    def remove(text, pair):
        stack, count = [], 0
        for c in text:
            if stack and stack[-1] + c == pair:
                stack.pop()
                count += 1
            else:
                stack.append(c)
        return "".join(stack), count
    # Always remove the better pair first.
    first, second = ("ab", "ba") if x >= y else ("ba", "ab")
    text, many = remove(text, first)
    text, few = remove(text, second)
    return many * max(x, y) + few * min(x, y)''', '''
def f(text, x, y):
    total = 0
    for part in re.split("[^ab]+", text):
        pairs = min(part.count("a"), part.count("b"))
        good = "ab" if x >= y else "ba"
        size = len(part)
        while good in part:
            part = part.replace(good, "", 1)
        better = (size - len(part)) // 2
        total += better * max(x, y) + (pairs - better) * min(x, y)
    return total''',
  [(('("ab", "ba") if x >= y else ("ba", "ab")', '("ab", "ba")'), "misread"), '''
def f(text, x, y):
    return text.count("ab") * x + text.count("ba") * y'''],
  ["Does removing the better pair first ever cost you something?", "No. In each part the total number of pairs stays the same.", "Remove the pair with more points first, with a stack that compares its top with the new letter. Then remove the other pair from what is left. Add up the points."],
  [["cabbaa", 2, 6], ["abab", 5, 1]], ["Remove ba twice. After that, no pair is left.", "ab twice gives 10."],
  lambda: [["a", 1, 1], ["ab", 3, 9], ["ba", 3, 9], ["bbaa", 9, 1], ["aabbab", 4, 5], ["acb", 7, 7]] + [[word(n, "aabbc"), r(1, 9), r(1, 9)] for n in (6, 10, 20, 50, 90)] + [[word(9000, "aaabbbc"), 300, 700]],
  ["1 <= len(text) <= 100000", "1 <= x, y <= 10000"], "O(n)", "O(n)")

E("shortest-subarray-with-sum-at-least-k", "shortest-profit-days", "The Shortest Good Stretch", "stack", "monotonic-stack",
  "`profit` holds the profit of each day, and it can be negative. Return the length of the shortest stretch of days in a row with a total of at least `k`, or -1 if there is none.",
  '''
def f(profit, k):
    shortest = inf
    total = 0
    # Pairs of (sum before the day, day), with rising sums.
    starts = deque([(0, 0)])
    for day, value in enumerate(profit, 1):
        total += value
        while starts and total - starts[0][0] >= k:
            shortest = min(shortest, day - starts.popleft()[1])
        # A later start with a smaller sum is always better.
        while starts and starts[-1][0] >= total:
            starts.pop()
        starts.append((total, day))
    return shortest if shortest < inf else -1''', '''
def f(profit, k):
    n = len(profit)
    for size in range(1, n + 1):
        if any(sum(profit[i:i + size]) >= k for i in range(n - size + 1)):
            return size
    return -1''',
  [(("        while starts and starts[-1][0] >= total:\n            starts.pop()\n", ""), "misread"), '''
def f(profit, k):
    best, total, start = inf, 0, 0
    for end, value in enumerate(profit):
        total += value
        while total >= k and start <= end:
            best = min(best, end - start + 1)
            total -= profit[start]
            start += 1
    return best if best < inf else -1'''],
  ["Why does the simple window fail here?", "Because of negative values: a longer stretch can have a smaller sum.", "Work with sums from the start. For each day you want the latest start whose sum is at least k smaller. Keep the possible starts in a queue with rising sums. Take good ones off the front, and drop those at the end that are not smaller than the new sum."],
  [[[4, -3, 6, 2, -1, 5], 8], [[2, -1], 3]], ["6 + 2 = 8.", "The largest sum is 2."],
  lambda: [[[1], 1], [[1], 2], [[84, -37, 32, 40, 95], 167], [[-5, 9], 9], [[1, -9, 5, 5], 10]] + [[ints(n, -9, 12), k] for n, k in ((5, 10), (9, 18), (15, 25), (40, 40), (90, 60))] + [[ints(9000, -100, 101), 9000]],
  ["1 <= len(profit) <= 100000", "-100000 <= profit[i] <= 100000", "1 <= k"], "O(n)", "O(n)")
