"""Well-known LeetCode questions, fifth part. See popular_1.py for how these packs work."""
import random
from placement_1 import bst, ints, word
from popular_1 import N1, T, grid, pack, tree, words
r = random.randint
P, E = pack()

def party(n):
    """A table of who knows whom. Half of the time it has a celebrity."""
    g = [[1 if i == j else int(random.random() < .6) for j in range(n)] for i in range(n)]
    if r(0, 1):
        star = r(0, n - 1)
        for i in range(n):
            g[star][i], g[i][star] = int(i == star), 1
    return [g]

E("find-the-celebrity", "star-at-the-party", "The Star at the Party", "two-pointers", "opposite-ends",
  "At a party, `knows[a][b]` is 1 if person a knows person b, and 0 if not. Everybody knows themselves. A star is a person whom everybody knows, but who knows nobody else. Return the number of the star, or -1 if there is none. Try to look at as few entries of the table as possible.",
  '''
def f(knows):
    n = len(knows)
    star = 0
    for person in range(1, n):
        # If the candidate knows somebody, only that person can still be the star.
        if knows[star][person]:
            star = person
    for person in range(n):
        if person != star and (knows[star][person] or not knows[person][star]):
            return -1
    return star''', '''
def f(knows):
    n = len(knows)
    for p in range(n):
        if sum(knows[p]) == 1 and all(knows[q][p] for q in range(n)):
            return p
    return -1''',
  [(("    for person in range(n):\n        if person != star and (knows[star][person] or not knows[person][star]):\n            return -1\n", ""), "missed_empty"), (("knows[star][person] or not knows[person][star]", "knows[star][person]"), "misread")],
  ["You ask: does a know b? Whom can you exclude after the answer?", "If yes, a is no star. If no, b is no star.", "Go through the guests with one candidate. If the candidate knows the next person, this person becomes the candidate. At the end one candidate is left. Check them against everybody."],
  [[[[1, 0, 1], [1, 1, 1], [0, 0, 1]]], [[[1, 1], [1, 1]]]], ["Everybody knows person 2, and person 2 knows only themselves.", "Both know each other."],
  lambda: [[[[1]]], [[[1, 0], [0, 1]]], [[[1, 1], [0, 1]]], [[[1, 0], [1, 1]]]] + [party(n) for n in (3, 3, 4, 4, 5, 6, 9, 20, 150)],
  ["1 <= number of people <= 500"], "O(n)", "O(1)")

# ---------------------------------------------------------------- 18
E("number-of-good-pairs", "equal-badge-pairs", "Pairs with the Same Badge", "hashing", "counting",
  "Return the number of pairs of places i < j in the list `badges` that hold the same number.",
  '''
def f(badges):
    pairs = 0
    seen = Counter()
    for badge in badges:
        # The new one makes a pair with every earlier copy.
        pairs += seen[badge]
        seen[badge] += 1
    return pairs''', '''
def f(badges):
    return sum(n * (n - 1) // 2 for n in Counter(badges).values())''',
  [(("        pairs += seen[badge]\n        seen[badge] += 1", "        seen[badge] += 1\n        pairs += seen[badge]"), "wrong_order"), '''
def f(badges):
    return len(badges) - len(set(badges))'''],
  ["How many new pairs does one more copy give?", "One for each copy that was there before.", "Keep a counter. For each badge first add the number of earlier copies to the answer, then count it."],
  [[[4, 1, 4, 4, 1]], [[1, 2, 3]]], ["Three pairs with 4 and one with 1.", "All are different."],
  lambda: [[[1]], [[1, 1]], [[1, 1, 1, 1]], [[5, 6, 5]]] + [[ints(n, 1, m)] for n, m in ((5, 3), (9, 4), (20, 5), (60, 10), (100, 3), (9000, 50))],
  ["1 <= len(badges) <= 10000"], "O(n)", "O(n)")

E("height-checker", "wrong-places-in-line", "Who Stands in the Wrong Place?", "arrays", "one-pass",
  "Children should stand in a line from small to tall. `heights` shows how they stand now. Return the number of places where the height differs from the height that belongs there.",
  '''
def f(heights):
    return sum(now != right for now, right in zip(heights, sorted(heights)))''', '''
def f(heights):
    # Counting sort: go through the possible heights in order.
    count = Counter(heights)
    height, wrong = min(heights), 0
    for now in heights:
        while count[height] == 0:
            height += 1
        wrong += now != height
        count[height] -= 1
    return wrong''',
  ['''
def f(heights):
    return sum(a > b for a, b in zip(heights, heights[1:]))'''],
  ["How do you find out what belongs at each place?", "Sort a copy of the list.", "Compare the list with its sorted copy, place by place, and count the differences."],
  [[[3, 1, 4, 2, 2]], [[5, 6]]], ["Sorted: 1 2 2 3 4. All five places differ.", "Everybody stands right."],
  lambda: [[[1]], [[2, 1]], [[1, 1, 1]], [[1, 2, 3, 5, 4]]] + [[ints(n, 1, m)] for n, m in ((4, 5), (7, 4), (12, 9), (40, 20), (100, 100))],
  ["1 <= len(heights) <= 100", "1 <= heights[i] <= 100"], "O(n log n)", "O(n)")

E("number-complement", "opposite-switchboard", "The Opposite Switchboard", "others", "bit-tricks",
  "Write the positive `number` in binary, without zeros in front. Turn every 0 into 1 and every 1 into 0. Return the result as a normal number.",
  '''
def f(number):
    # The mask has a 1 for every bit of the number.
    mask = (1 << number.bit_length()) - 1
    return number ^ mask''', '''
def f(number):
    return int("".join("1" if bit == "0" else "0" for bit in bin(number)[2:]), 2)''',
  [(("number ^ mask", "~number"), "python_slip"), (("number.bit_length())", "number.bit_length() + 1)"), "off_by_one")],
  ["Which operation turns a bit round?", "XOR with 1.", "Build a number that has only 1s and is as long as the given one: (1 << length) - 1. XOR with it turns every bit round. Without the mask, Python would also turn the endless zeros in front."],
  [[10], [7]], ["1010 becomes 0101.", "111 becomes 000."],
  lambda: [[1], [2], [3], [4], [5], [8], [100], [2**31 - 1], [2**30], [r(1, 5000)], [r(10**5, 10**9)]],
  ["1 <= number < 2147483648"], "O(1)", "O(1)")

E("minimum-absolute-difference", "closest-price-pairs", "All Closest Pairs", "greedy", "sort-then-pick",
  "All `prices` are different. Find the smallest difference between any two prices. Return all pairs `[a, b]` with a < b that have exactly this difference, sorted by a.",
  '''
def f(prices):
    prices = sorted(prices)
    smallest = min(b - a for a, b in zip(prices, prices[1:]))
    # The closest prices are neighbours in sorted order.
    return [[a, b] for a, b in zip(prices, prices[1:]) if b - a == smallest]''', '''
def f(prices):
    pairs = [sorted(p) for p in combinations(prices, 2)]
    smallest = min(b - a for a, b in pairs)
    return sorted([a, b] for a, b in pairs if b - a == smallest)''',
  [(("    prices = sorted(prices)\n", ""), "wrong_order"), (("== smallest]", "== smallest][:1]"), "misread")],
  ["Where do the two closest prices stand after sorting?", "Side by side.", "Sort the prices. One walk over all neighbours finds the smallest difference, a second one collects every pair that has it."],
  [[[14, 3, 9, 6, 20]], [[8, 2]]], ["3 and 6, and 6 and 9, are 3 apart.", "Only one pair."],
  lambda: [[[1, 2]], [[4, 2, 1, 3]], [[-5, 5, 0]], [[1, 3, 6, 10, 15]]] + [[random.sample(range(-4 * n, 4 * n), n)] for n in (4, 6, 10, 25, 60)] + [[random.sample(range(-10**6, 10**6), 9000)]],
  ["2 <= len(prices) <= 100000"], "O(n log n)", "O(n)")

def ordered(n, k):
    b = random.sample(range(0, 30), k)
    return [b + ints(n, 0, 0) and random.sample(b + [random.choice(b) for _ in range(n)] + ints(n // 2, 30, 60), k + n + n // 2), b]

E("relative-sort-array", "guest-list-first", "The Guest List Comes First", "hashing", "counting",
  "Sort the numbers in `people` like this: first come the numbers that are on the list `vip`, in the order of this list, with all their copies. Then come all other numbers from small to large. The numbers in `vip` are different, and each one is in `people`.",
  '''
def f(people, vip):
    place = {number: i for i, number in enumerate(vip)}
    # Numbers without a place come last and are sorted by their value.
    return sorted(people, key=lambda number: (place.get(number, len(vip)), number))''', '''
def f(people, vip):
    count = Counter(people)
    result = []
    for number in vip:
        result += [number] * count.pop(number)
    for number in sorted(count):
        result += [number] * count[number]
    return result''',
  [(("(place.get(number, len(vip)), number)", "place.get(number, len(vip))"), "wrong_order"), (("place.get(number, len(vip))", "place.get(number, -1)"), "misread")],
  ["Which two parts does the answer have?", "The numbers from the list in its order, and the rest sorted.", "Count all numbers. Write each vip number as often as it appears. Then add the numbers that are left in sorted order. With a sort key this is one line: the place in the list, then the value."],
  [[[5, 9, 2, 7, 9, 1, 2], [9, 2]], [[3, 1], [3, 1]]], ["9 9, 2 2, and then 1, 5, 7.", "Everybody is on the list."],
  lambda: [[[1], [1]], [[1, 2], [2]], [[4, 4, 3], [4]], [[8, 0, 9, 9], [9]]] + [ordered(n, k) for n, k in ((3, 2), (6, 3), (10, 4), (25, 6), (60, 10), (500, 25))],
  ["1 <= len(people) <= 1000", "0 <= people[i] <= 1000"], "O(n log n)", "O(n)")

E("maximum-count-of-positive-integer-and-negative-integer", "frost-or-warm-days", "More Frost or More Warm Days?", "binary-search", "binary-search",
  "`temperatures` is sorted from low to high. Count the values below 0 and the values above 0. Return the larger of the two counts. A 0 belongs to neither. Try to do it without looking at every value.",
  '''
def f(temperatures):
    def first(limit):
        # The first place with a value of at least limit.
        low, high = 0, len(temperatures)
        while low < high:
            middle = (low + high) // 2
            if temperatures[middle] < limit:
                low = middle + 1
            else:
                high = middle
        return low
    return max(first(0), len(temperatures) - first(1))''', '''
def f(temperatures):
    return max(sum(t < 0 for t in temperatures), sum(t > 0 for t in temperatures))''',
  [(("first(1)", "first(0)"), "off_by_one"), (("max(first(0)", "min(first(0)"), "misread")],
  ["In a sorted list, where do the negative values end?", "At the first value that is at least 0.", "One binary search finds the first value >= 0, its place is the number of negative ones. A second one finds the first value >= 1. Everything from there on is positive."],
  [[[-7, -2, 0, 0, 3, 5, 8]], [[0, 0]]], ["Two below and three above 0.", "Neither."],
  lambda: [[[1]], [[-1]], [[0]], [[-3, -2, -1]], [[-1, 0, 0, 1]]] + [[sorted(ints(n, a, b))] for n, a, b in ((5, -5, 5), (9, -9, 3), (20, -4, 9), (60, -2, 2), (2000, -2000, 2000))],
  ["1 <= len(temperatures) <= 2000"], "O(log n)", "O(1)")

E("find-the-prefix-common-array-of-two-arrays", "same-cards-so-far", "The Same Cards So Far", "hashing", "hash-lookup",
  "Two players each hold the cards 1 to n in their own order, `a` and `b`. They lay them down one by one at the same time. After each round, count the numbers that both players have already laid. Return the list of these counts.",
  '''
def f(a, b):
    seen = set()
    both = 0
    counts = []
    for x, y in zip(a, b):
        for card in (x, y):
            # The second time a number appears, both players have laid it.
            if card in seen:
                both += 1
            seen.add(card)
        counts.append(both)
    return counts''', '''
def f(a, b):
    return [len(set(a[:i]) & set(b[:i])) for i in range(1, len(a) + 1)]''',
  [('''
def f(a, b):
    return [*accumulate(int(x == y) for x, y in zip(a, b))]'''), (("            if card in seen:\n                both += 1\n            seen.add(card)", "            seen.add(card)\n            if card in seen:\n                both += 1"), "wrong_order")],
  ["How often does each number appear in both lists together?", "Exactly twice. What does the second time mean?", "Go through both lists at the same time with one set. If a number is already in the set, the other player has laid it before, so the count grows by one."],
  [[[2, 4, 1, 3], [4, 2, 3, 1]], [[1, 2], [1, 2]]], ["After round 2 both have laid 2 and 4.", "One more in every round."],
  lambda: [[[1], [1]], [[1, 2], [2, 1]], [[1, 2, 3], [3, 1, 2]]] + [[random.sample(range(1, n + 1), n), random.sample(range(1, n + 1), n)] for n in (4, 5, 6, 8, 12, 25, 50)],
  ["1 <= n <= 50"], "O(n)", "O(n)")

E("minimize-maximum-pair-sum-in-array", "balanced-lift-pairs", "Two in Each Lift", "greedy", "sort-then-pick",
  "An even number of boxes must be put into pairs, two in each lift. Return the smallest possible weight of the heaviest pair.",
  '''
def f(weights):
    weights = sorted(weights)
    # The heaviest box goes with the lightest one.
    return max(weights[i] + weights[-1 - i] for i in range(len(weights) // 2))''', '''
def f(weights):
    ordered = sorted(weights)
    def possible(limit):
        left, right = 0, len(ordered) - 1
        while left < right:
            if ordered[left] + ordered[right] > limit:
                return False
            left, right = left + 1, right - 1
        return True
    low, high = 0, 2 * max(weights)
    while low < high:
        middle = (low + high) // 2
        if possible(middle):
            high = middle
        else:
            low = middle + 1
    return low''',
  [(("    weights = sorted(weights)\n", ""), "wrong_order"), (("max(weights[i]", "min(weights[i]"), "misread"), '''
def f(weights):
    weights = sorted(weights)
    return weights[-1] + weights[-2]'''],
  ["Who should ride with the heaviest box?", "The lightest one, so that this pair gets as light as possible.", "Sort the weights. Pair the first with the last, the second with the last but one, and so on. The heaviest of these pairs is the answer."],
  [[[8, 3, 5, 9]], [[4, 4]]], ["9 + 3 and 8 + 5.", "Only one pair."],
  lambda: [[[1, 9]], [[1, 1, 1, 9]], [[3, 5, 4, 2, 4, 6]], [[7, 7, 1, 1]]] + [[ints(n, 1, 50)] for n in (4, 6, 10, 30, 80)] + [[ints(9000, 1, 10**5)]],
  ["2 <= len(weights) <= 100000, an even number"], "O(n log n)", "O(n)")

E("sort-vowels-in-a-string", "vowels-line-up", "The Vowels Line Up", "greedy", "sort-then-pick",
  "In `text`, only the vowels change their places: a, e, i, o, u and also A, E, I, O, U. Sort them by their character code, so all capital letters come before the small ones. All other letters stay where they are. Return the new text.",
  '''
def f(text):
    vowels = "aeiouAEIOU"
    # Sorted from large to small, so that pop gives the next smallest one.
    waiting = sorted((c for c in text if c in vowels), reverse=True)
    return "".join(waiting.pop() if c in vowels else c for c in text)''', '''
def f(text):
    chars = list(text)
    places = [i for i, c in enumerate(text) if c.lower() in "aeiou"]
    for place, c in zip(places, sorted(text[i] for i in places)):
        chars[place] = c
    return "".join(chars)''',
  [(('vowels = "aeiouAEIOU"', 'vowels = "aeiou"'), "misread"), ((", reverse=True", ""), "wrong_order")],
  ["Which places can change?", "Only those with a vowel. Sort the vowels on their own.", "Collect the vowels and sort them. Walk through the text: at each vowel place write the next vowel from the sorted list, and copy all other letters."],
  [["cUpobEar"], ["rhythm"]], ["The vowels U o E a become E U a o.", "There is no vowel."],
  lambda: [["a"], ["ba"], ["ea"], ["aE"], ["uoiea"], ["lYmpH"]] + [[word(n, "abeEioUtx")] for n in (5, 9, 20, 60, 9000)],
  ["1 <= len(text) <= 100000, only letters"], "O(n log n)", "O(n)")

E("buddy-strings", "one-swap-to-match", "Exactly One Swap", "hashing", "hash-lookup",
  "Return True if you can get the text `goal` from `text` by swapping exactly two letters at different places. You must swap once, even if both texts are equal already.",
  '''
def f(text, goal):
    if len(text) != len(goal):
        return False
    if text == goal:
        # Swapping two equal letters changes nothing.
        return len(set(text)) < len(text)
    different = [(a, b) for a, b in zip(text, goal) if a != b]
    return len(different) == 2 and different[0] == different[1][::-1]''', '''
def f(text, goal):
    for i, j in combinations(range(len(text)), 2):
        if text[:i] + text[j] + text[i + 1:j] + text[i] + text[j + 1:] == goal:
            return True
    return False''',
  [(("return len(set(text)) < len(text)", "return True"), "misread"), ((" and different[0] == different[1][::-1]", ""), "misread")],
  ["If both texts are equal, when is a swap possible?", "If a letter appears twice: swap the two copies.", "Different lengths never work. For equal texts, look for a repeated letter. Otherwise there must be exactly two places that differ, and their letters must fit crosswise."],
  [["plum", "pmul"], ["go", "go"]], ["Swap l and m.", "A swap would give og."],
  lambda: [["ab", "ba"], ["ab", "ab"], ["aa", "aa"], ["ab", "abc"], ["abcd", "badc"], ["ab", "ca"], ["a", "a"], ["aab", "aac"]] + [(lambda s, i, j: [s, s[:i] + s[j] + s[i + 1:j] + s[i] + s[j + 1:]])(word(n, "abcd"), *sorted(random.sample(range(n), 2))) for n in (5, 12, 60)] + [[word(6, "ab"), word(6, "ab")]],
  ["1 <= len(text), len(goal) <= 20000"], "O(n)", "O(n)")

E("maximize-happiness-of-selected-children", "cheer-before-it-fades", "Before the Cheer Fades", "greedy", "sort-then-pick",
  "Children wait for a balloon, and `joy[i]` is the joy of child i. You give out `k` balloons, one per turn. After each turn, the joy of every child who is still waiting drops by 1, but never below 0. The joy of a chosen child counts as it is at that moment. Return the largest total joy.",
  '''
def f(joy, k):
    total = 0
    for turn, value in enumerate(sorted(joy, reverse=True)[:k]):
        # In turn 0 nothing is lost yet.
        total += max(0, value - turn)
    return total''', '''
def f(joy, k):
    left = list(joy)
    total = 0
    for _ in range(k):
        best = max(left)
        left.remove(best)
        total += best
        left = [max(0, value - 1) for value in left]
    return total''',
  [((", reverse=True", ""), "wrong_order"), (("max(0, value - turn)", "value - turn"), "missed_empty")],
  ["Who loses the most if they have to wait?", "Everybody loses the same, as long as they are above 0. So choose the happiest first.", "Sort from large to small and take the first k. The child in turn i has lost i by then, but never goes below 0."],
  [[[4, 9, 2, 6], 3], [[1, 1, 1], 3]], ["9, then 6 - 1, then 4 - 2.", "Only the first child still has joy."],
  lambda: [[[5], 1], [[1, 2], 2], [[7, 7], 1], [[2, 3, 4, 5], 1]] + [[ints(n, 1, m), k] for n, m, k in ((4, 5, 4), (7, 9, 5), (15, 12, 10), (60, 30, 50), (9000, 10**6, 4000))],
  ["1 <= k <= len(joy) <= 200000", "1 <= joy[i] <= 100000000"], "O(n log n)", "O(n)")

E("all-elements-in-two-binary-search-trees", "merge-two-family-trees", "Two Trees, One List", "trees", "search-tree-order",
  "Return all numbers of the two binary search trees `a` and `b` in one list, from small to large. The trees can be empty.",
  '''
def f(a, b):
    def in_order(node, out):
        if node:
            in_order(node.left, out)
            out.append(node.val)
            in_order(node.right, out)
        return out
    left, right = in_order(a, []), in_order(b, [])
    # Both lists are sorted, so merge them.
    merged, i, j = [], 0, 0
    while i < len(left) or j < len(right):
        if j == len(right) or i < len(left) and left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged''', '''
def f(a, b):
    values, stack = [], [a, b]
    while stack:
        node = stack.pop()
        if node:
            values.append(node.val)
            stack += [node.left, node.right]
    return sorted(values)''',
  [(("while i < len(left) or j < len(right):\n        if j == len(right) or i < len(left) and left[i] <= right[j]:", "while i < len(left) and j < len(right):\n        if left[i] <= right[j]:"), "missed_empty")],
  ["In which order do you get the numbers of one search tree sorted?", "Left side, node, right side.", "Read both trees in this order into two sorted lists. Then merge them: always take the smaller front number."],
  [[[4, 1, 9], [5, 4]], [[], [2, 1]]], ["The 4 is in both trees.", "The first tree is empty."],
  lambda: [[[], []], [[1], []], [[1], [1]], [[1, None, 8], [8, 1]]] + [[bst(random.sample(range(-60, 60), n)), bst(random.sample(range(-60, 60), m))] for n, m in ((3, 4), (6, 2), (9, 9), (25, 30))] + [[bst(random.sample(range(10**5), 1500)), bst(random.sample(range(10**5), 2000))]],
  ["0 <= number of nodes in each tree <= 5000"], "O(n + m)", "O(n + m)", kinds=["tree", "tree"])

E("shortest-distance-to-a-character", "nearest-bus-stop-letter", "How Far Is the Nearest One?", "arrays", "one-pass",
  "`letter` appears at least once in `text`. For every place in the text, return the distance to the nearest place with this letter, as a list.",
  '''
def f(text, letter):
    n = len(text)
    distance = [inf] * n
    for order in (range(n), range(n - 1, -1, -1)):
        last = inf
        for i in order:
            # Count the steps since the letter was seen last.
            last = 0 if text[i] == letter else last + 1
            distance[i] = min(distance[i], last)
    return distance''', '''
def f(text, letter):
    places = [i for i, c in enumerate(text) if c == letter]
    return [min(abs(i - p) for p in places) for i in range(len(text))]''',
  [((", range(n - 1, -1, -1)", ","), "misread"), '''
def f(text, letter):
    return [abs(i - text.index(letter)) for i in range(len(text))]'''],
  ["The nearest one can be on the left or on the right. How do you find both?", "Walk once from each side.", "Walk from the left and count the steps since the letter was seen last. Do the same from the right. For every place keep the smaller number."],
  [["orange tree", "e"], ["zz", "z"]], ["e stands at the places 5, 9 and 10.", "Every place has the letter."],
  lambda: [["a", "a"], ["ab", "a"], ["ba", "a"], ["bab", "a"], ["abbbba", "a"]] + [["".join(random.sample(word(n, "bcd") + "a" * k, n + k)), "a"] for n, k in ((5, 1), (9, 2), (20, 3), (60, 4), (4000, 9))],
  ["1 <= len(text) <= 10000"], "O(n)", "O(1) besides the answer")

E("minimum-value-to-get-positive-step-by-step-sum", "never-below-one-coin", "Never Below One Coin", "arrays", "prefix-sum",
  "You start a game with some coins. In round i, `changes[i]` coins are added, or taken if it is negative. You must have at least 1 coin after every round, and also at the start. Return the smallest whole number of coins to start with.",
  '''
def f(changes):
    total = lowest = 0
    for change in changes:
        total += change
        lowest = min(lowest, total)
    # At the lowest point exactly 1 coin must be left.
    return 1 - lowest''', '''
def f(changes):
    start = 1
    while True:
        coins = start
        for change in changes:
            coins += change
            if coins < 1:
                break
        else:
            return start
        start += 1''',
  [(("total = lowest = 0", "total, lowest = 0, inf"), "wrong_start"), (("return 1 - lowest", "return -lowest"), "off_by_one"), '''
def f(changes):
    return max(1, 1 - sum(changes))'''],
  ["When is it most dangerous?", "At the point where the running sum is lowest.", "Carry the running sum from 0 and remember its lowest value, but never more than 0. The start must lift this lowest point to 1, so it is 1 minus the lowest value."],
  [[[-2, 5, -6, 1]], [[3, 1]]], ["The lowest sum is -3 after round 3.", "Even 1 coin is enough."],
  lambda: [[[1]], [[-1]], [[-3, 2, -3, 4, 2]], [[-5, -2, 9]], [[1, -2, -3]]] + [[ints(n, -9, 9)] for n in (4, 7, 15, 40, 100)],
  ["1 <= len(changes) <= 100", "-100 <= changes[i] <= 100"], "O(n)", "O(1)")

E("maximum-odd-binary-number", "largest-odd-lamp-row", "The Largest Odd Number of Lamps", "greedy", "sort-then-pick",
  "`bits` is a text of 0 and 1 with at least one 1. Put its signs into a new order so that the binary number is odd and as large as possible. Zeros in front are allowed. Return the new text.",
  '''
def f(bits):
    ones = bits.count("1")
    # One 1 goes to the end to make it odd, all others to the front.
    return "1" * (ones - 1) + "0" * (len(bits) - ones) + "1"''', '''
def f(bits):
    row = sorted(bits, reverse=True)
    last = row.index("0") - 1 if "0" in row else len(row) - 1
    row.append(row.pop(last))
    return "".join(row)''',
  ['''
def f(bits):
    return "".join(sorted(bits, reverse=True))''', '''
def f(bits):
    return "".join(sorted(bits))'''],
  ["What makes a binary number odd?", "A 1 at the end.", "Count the 1s. Keep one for the last place and put all others at the front. The zeros stand between them."],
  [["01101"], ["100"]], ["11001 is the largest odd order.", "The only 1 must go to the end."],
  lambda: [["1"], ["01"], ["10"], ["111"], ["0001"], ["1110"]] + [[word(n, "01") + "1"] for n in (4, 8, 20, 60, 99)],
  ["1 <= len(bits) <= 100"], "O(n)", "O(n)")

def with_magic(n, m):
    g = grid(n, m, 0, 10)
    for _ in range(max(1, n * m // 25)):
        i, j, base = r(0, n - 3), r(0, m - 3), [[4, 9, 2], [3, 5, 7], [8, 1, 6]]
        for _ in range(r(0, 3)): base = [list(x) for x in zip(*base[::-1])]
        for a in range(3): g[i + a][j:j + 3] = base[a]
    return [g]

E("magic-squares-in-grid", "magic-tiles-on-floor", "Magic Squares in the Floor", "arrays", "matrix-walk",
  "A magic square has 3 rows and 3 columns with the numbers 1 to 9, each exactly once, and all rows, all columns and both diagonals have the same sum. Return how many 3 by 3 parts of the grid `floor` are magic squares. They may overlap. The grid can hold other numbers too.",
  '''
def f(floor):
    def magic(r, c):
        square = [floor[r + i][c:c + 3] for i in range(3)]
        if sorted(sum(square, [])) != list(range(1, 10)):
            return False
        lines = square + [list(column) for column in zip(*square)]
        lines += [[square[i][i] for i in range(3)], [square[i][2 - i] for i in range(3)]]
        # The numbers 1 to 9 make 45, so each line must have 15.
        return all(sum(line) == 15 for line in lines)
    return sum(magic(r, c) for r in range(len(floor) - 2) for c in range(len(floor[0]) - 2))''', '''
def f(floor):
    # Around the 5 in the middle there are only two circles, read forwards or backwards.
    ring, count = "8167294381672943", 0
    for r in range(1, len(floor) - 1):
        for c in range(1, len(floor[0]) - 1):
            around = [floor[r + a][c + b] for a, b in ((-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1))]
            text = "".join(map(str, around))
            if floor[r][c] == 5 and around[0] % 2 == 0 and max(around) < 10 and (text in ring or text in ring[::-1]):
                count += 1
    return count''',
  [(("        if sorted(sum(square, [])) != list(range(1, 10)):\n            return False\n", ""), "misread"), (("range(len(floor) - 2)", "range(len(floor) - 3)"), "off_by_one")],
  ["Which two tests does each 3 by 3 part need?", "The numbers 1 to 9 once each, and eight lines with the same sum.", "Go through every possible top left corner. Collect the nine numbers and compare them, sorted, with 1 to 9. Then check three rows, three columns and two diagonals: each must have the sum 15."],
  [[[[8, 1, 6, 0], [3, 5, 7, 2], [4, 9, 2, 4]]], [[[5, 5, 5], [5, 5, 5], [5, 5, 5]]]], ["The left part is magic.", "The sums are equal, but the numbers repeat."],
  lambda: [[[[8]]], [[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], [[[2, 7, 6], [9, 5, 1], [4, 3, 8]]], [[[4, 3, 8, 4], [9, 5, 1, 9], [2, 7, 6, 2]]], [[[10, 3, 5], [1, 6, 11], [7, 9, 2]]]] + [with_magic(n, m) for n, m in ((3, 5), (4, 4), (5, 5), (6, 9), (10, 10))],
  ["1 <= rows, columns <= 10", "0 <= number <= 15"], "O(rows * columns)", "O(1)")

# ---------------------------------------------------------------- 19
E("find-all-duplicates-in-an-array", "tickets-sold-twice", "Tickets Sold Twice", "arrays", "rewrite-in-place",
  "A theatre has n seats, 1 to n. The list `sold` has n entries, and each seat appears in it once, twice or not at all. Return all seats that were sold twice, in any order. Try to do it without a second list or a set.",
  '''
def f(sold):
    twice = []
    for number in sold:
        seat = abs(number)
        # A minus sign at place seat - 1 means: this seat was seen before.
        if sold[seat - 1] < 0:
            twice.append(seat)
        else:
            sold[seat - 1] = -sold[seat - 1]
    return twice''', '''
def f(sold):
    return [seat for seat, times in Counter(sold).items() if times == 2]''',
  [(("seat = abs(number)", "seat = number"), "python_slip"), (("            twice.append(seat)", "            twice.append(-number)"), "wrong_return")],
  ["The numbers go from 1 to n, and there are n places. What can you do with that?", "Every seat has its own place in the list, where you can leave a mark.", "For each seat look at place seat - 1. If the number there is positive, make it negative as a mark. If it is already negative, the seat came before. Read numbers with abs, because they may carry a mark."],
  [[[4, 1, 5, 4, 1]], [[2, 1]]], ["Seats 4 and 1.", "Every seat was sold once."],
  lambda: [[[1]], [[1, 1]], [[2, 2]], [[4, 3, 2, 7, 8, 2, 3, 1]]] + [[random.sample([x for x in range(1, n + 1) for _ in range(2)], n)] for n in (4, 6, 9, 20, 60, 90, 9000)],
  ["1 <= n <= 100000"], "O(n)", "O(1) besides the answer", compare="return_unordered")

E("arranging-coins", "coin-staircase-rows", "The Coin Staircase", "binary-search", "search-the-answer",
  "You build a staircase from `n` coins: 1 coin in the first row, 2 in the second, 3 in the third and so on. Return the number of complete rows. `n` can be very large.",
  '''
def f(n):
    low, high = 0, n
    while low < high:
        rows = (low + high + 1) // 2
        # So many coins are needed for this number of rows.
        if rows * (rows + 1) // 2 <= n:
            low = rows
        else:
            high = rows - 1
    return low''', '''
def f(n):
    rows = 0
    while n > rows:
        rows += 1
        n -= rows
    return rows''',
  [(("<= n:", "< n:"), "off_by_one"), (("        else:\n            high = rows - 1\n    return low", "        else:\n            high = rows - 1\n    return low + 1"), "off_by_one")],
  ["How many coins do k rows need?", "k * (k + 1) / 2.", "Look for the largest number of rows that needs at most n coins. A binary search halves the range in each step. Taking the coins away row by row also works, but is slower."],
  [[13], [6]], ["1 + 2 + 3 + 4 = 10. The fifth row has only 3 coins.", "1 + 2 + 3 is exactly 6."],
  lambda: [[1], [2], [3], [4], [5], [10], [11], [2147483647], [5000050000], [5000049999], [r(1, 10**6)]],
  ["1 <= n <= 10000000000"], "O(log n)", "O(1)")

E("repeated-dna-sequences", "pattern-of-ten-repeats", "Patterns of Ten That Repeat", "sliding-window", "fixed-window",
  "A knitting pattern is a long text of the letters A, C, G and T. Return all pieces of exactly 10 letters that appear more than once in it, each piece only once and in any order. The places may overlap.",
  '''
def f(pattern):
    seen, repeated = set(), set()
    for i in range(len(pattern) - 9):
        piece = pattern[i:i + 10]
        if piece in seen:
            repeated.add(piece)
        seen.add(piece)
    return sorted(repeated)''', '''
def f(pattern):
    count = Counter(pattern[i:i + 10] for i in range(len(pattern) - 9))
    return [piece for piece in count if count[piece] > 1]''',
  [(("range(len(pattern) - 9)", "range(len(pattern) - 10)"), "off_by_one"), (("range(len(pattern) - 9)", "range(0, len(pattern) - 9, 10)"), "misread")],
  ["How many pieces of 10 letters are there?", "One for each start, so len - 9.", "Slide over the text. Keep one set with all pieces so far and one with those that came again. A set for the answer makes sure that nothing is listed twice."],
  [["CGTACGTACGTACG"], ["ACGT"]], ["CGTACGTACG starts at 0 and at 4.", "The text is too short."],
  lambda: [["A"], ["A" * 10], ["A" * 11], ["A" * 13], ["AC" * 6], ["ACGTTGCAAC" + "ACGTTGCAAC"], ["TACGTTGCAA" + "G" + "TACGTTGCAA"]] + [[word(n, "AC")] for n in (30, 90, 1200)] + [[(lambda s: s + word(40, "ACGT") + s)(word(14, "ACGT"))], [word(20000, "ACGT")]],
  ["1 <= len(pattern) <= 100000"], "O(n)", "O(n)", compare="return_unordered")

E("find-bottom-left-tree-value", "lowest-left-fruit", "The Lowest Fruit on the Left", "trees", "tree-level-order",
  "Return the number of the node that stands farthest to the left on the lowest level of a binary tree.",
  '''
def f(root):
    queue = deque([root])
    while queue:
        node = queue.popleft()
        # Right before left: then the last node is the lowest one on the left.
        if node.right:
            queue.append(node.right)
        if node.left:
            queue.append(node.left)
    return node.val''', '''
def f(root):
    best = (0, None)
    def visit(node, depth):
        nonlocal best
        if node:
            if depth > best[0]:
                best = (depth, node.val)
            visit(node.left, depth + 1)
            visit(node.right, depth + 1)
    visit(root, 1)
    return best[1]''',
  ['''
def f(root):
    while root.left or root.right:
        root = root.left or root.right
    return root.val''', (("        if node.right:\n            queue.append(node.right)\n        if node.left:\n            queue.append(node.left)", "        if node.left:\n            queue.append(node.left)\n        if node.right:\n            queue.append(node.right)"), "wrong_order")],
  ["Is it enough to always go left?", "No, the lowest level can be on the right side of the tree.", "Go through the tree level by level and remember the first node of each level. A nice trick: put the right child into the queue before the left one. Then the very last node is the answer."],
  [[[6, 2, 9, 4, None, 7, 5, None, None, 3]], [[1, 2]]], ["Only 3 is on level 4.", "2 is alone on its level."],
  lambda: [[[1]], [[2, 1, 3]], [[1, None, 2]], [[1, 2, 3, None, None, 4]], [[1, 2, 3, None, 4, 5, 6]]] + [[tree(n, 0, 99)] for n in (6, 9, 15, 40, 90, 900)],
  ["1 <= number of nodes <= 10000"], "O(n)", "O(n)", kinds=T)

E("count-binary-substrings", "equal-blocks-of-lights", "Equal Blocks of Lights", "sliding-window", "stretching-window",
  "`lights` is a text of 0 and 1. Count the pieces without gaps that have equally many 0s and 1s and in which all 0s stand together and all 1s stand together, like 0011 or 10. Pieces at different places count separately.",
  '''
def f(lights):
    total = before = 0
    run = 1
    for a, b in zip(lights, lights[1:]):
        if a == b:
            run += 1
        else:
            # Between two blocks there are as many pieces as the smaller one is long.
            total += min(before, run)
            before, run = run, 1
    return total + min(before, run)''', '''
def f(lights):
    n = len(lights)
    good = 0
    for i in range(n):
        for size in range(1, (n - i) // 2 + 1):
            part = lights[i:i + 2 * size]
            good += part in ("0" * size + "1" * size, "1" * size + "0" * size)
    return good''',
  [(("return total + min(before, run)", "return total"), "off_by_one"), (("min(before, run)\n            before", "1\n            before"), "misread")],
  ["Where must the middle of such a piece be?", "Where a block of 0s meets a block of 1s, or the other way round.", "Measure the blocks of equal signs. Two neighbouring blocks with the lengths a and b give min(a, b) pieces. Do not forget the last pair of blocks."],
  [["0011101"], ["1111"]], ["0011, 01, 10 and 01.", "There is only one block."],
  lambda: [["0"], ["01"], ["10"], ["0011"], ["10101"], ["00110011"]] + [[word(n, "01")] for n in (6, 10, 25, 60)] + [["0" * 4000 + "1" * 5000 + word(900, "01")]],
  ["1 <= len(lights) <= 100000"], "O(n)", "O(1)")

E("cousins-in-binary-tree", "cousins-in-family-tree", "Are They Cousins?", "trees", "tree-level-order",
  "All numbers in a family tree, a binary tree, are different. Two people are cousins if they are on the same level but have different parents. Return True if `x` and `y` are cousins. Both are in the tree and different.",
  '''
def f(root, x, y):
    found = []
    queue = deque([(root, None, 0)])
    while queue:
        node, parent, level = queue.popleft()
        if node.val in (x, y):
            found.append((parent, level))
        for child in (node.left, node.right):
            if child:
                queue.append((child, node.val, level + 1))
    (parent_x, level_x), (parent_y, level_y) = found
    return level_x == level_y and parent_x != parent_y''', '''
def f(root, x, y):
    row = [root]
    while row:
        pairs = [[c.val for c in (n.left, n.right) if c] for n in row]
        below = sum(pairs, [])
        if x in below or y in below:
            return x in below and y in below and not any(x in p and y in p for p in pairs)
        row = [c for n in row for c in (n.left, n.right) if c]
    return False''',
  [((" and parent_x != parent_y", ""), "misread"), (("level_x == level_y and parent_x != parent_y", "parent_x != parent_y"), "misread")],
  ["Which two things do you need to know about each person?", "The level and the parent.", "Go through the tree and carry the parent and the level of every node. Compare both for x and y: equal levels, different parents."],
  [[[1, 4, 6, 2, None, 9], 2, 9], [[1, 4, 6, 2, 3], 2, 3]], ["Both are on level 3, under 4 and under 6.", "They are brothers or sisters."],
  lambda: [[[1, 2], 1, 2], [[1, 2, 3], 2, 3], [[1, 2, 3, 4], 4, 3], [[1, 2, 3, None, 4, None, 5], 5, 4], [[1, 2, 3, 4, 5, 6, 7], 5, 6]] + [(lambda t: [t, *random.sample([v for v in t if v is not None], 2)])((lambda t, v: [None if q is None else v.pop() for q in t])(tree(n), random.sample(range(1, 9 * n), n))) for n in (6, 8, 12, 15, 20, 60, 100)],
  ["2 <= number of nodes <= 100"], "O(n)", "O(n)", kinds=["tree", None, None])

E("minimum-operations-to-reduce-x-to-zero", "eat-from-both-ends", "Biting from Both Ends", "sliding-window", "stretching-window",
  "In one step you take the first or the last number of the list away and subtract it from `x`. Return the smallest number of steps after which x is exactly 0, or -1 if that is impossible.",
  '''
def f(numbers, x):
    # What stays in the middle must have exactly this sum.
    goal = sum(numbers) - x
    if goal < 0:
        return -1
    longest, total, start = -1, 0, 0
    for end, number in enumerate(numbers):
        total += number
        while total > goal:
            total -= numbers[start]
            start += 1
        if total == goal:
            longest = max(longest, end - start + 1)
    return len(numbers) - longest if longest >= 0 else -1''', '''
def f(numbers, x):
    n = len(numbers)
    options = [a + b for a in range(n + 1) for b in range(n + 1 - a) if sum(numbers[:a]) + sum(numbers[n - b:]) == x]
    return min(options, default=-1)''',
  [(("    if goal < 0:\n        return -1\n", ""), "missed_empty"), '''
def f(numbers, x):
    i, j, steps = 0, len(numbers) - 1, 0
    while x > 0 and i <= j:
        if numbers[i] > numbers[j]:
            x -= numbers[i]
            i += 1
        else:
            x -= numbers[j]
            j -= 1
        steps += 1
    return steps if x == 0 else -1'''],
  ["You take numbers from both ends. What is left?", "One piece in the middle, and its sum is known: the total minus x.", "Look for the longest piece with the sum total - x. All numbers are positive, so a window that grows and shrinks finds it. The answer is the length of the list minus the length of the piece."],
  [[[4, 1, 7, 2, 3], 9], [[5, 6], 4]], ["4 from the left, then 3 and 2 from the right.", "Even one number is too much."],
  lambda: [[[1], 1], [[1], 2], [[1, 1], 2], [[3, 2, 20, 1, 1, 3], 10], [[5, 6, 7, 8, 9], 4], [[2, 2], 9]] + [(lambda a, i, j: [a, sum(a[:i]) + sum(a[j:]) or 1])(ints(n, 1, 9), *sorted(ints(2, 0, n))) for n in (5, 8, 15, 40, 60)] + [[ints(12000, 1, 50), 100000]],
  ["1 <= len(numbers) <= 100000", "1 <= numbers[i] <= 10000", "1 <= x <= 1000000000"], "O(n)", "O(1)")

E("longest-substring-with-at-least-k-repeating-characters", "popular-colours-ribbon", "Every Colour at Least k Times", "backtracking", "constraint-search",
  "A ribbon is a text with one letter per colour. Return the length of the longest piece without gaps in which every colour that appears comes at least `k` times. If there is none, return 0.",
  '''
def f(ribbon, k):
    count = Counter(ribbon)
    for colour in count:
        if count[colour] < k:
            # No good piece can contain this colour, so cut the ribbon there.
            return max(f(part, k) for part in ribbon.split(colour))
    return len(ribbon)''', '''
def f(ribbon, k):
    n = len(ribbon)
    best = 0
    for i in range(n):
        count = Counter()
        for j in range(i, n):
            count[ribbon[j]] += 1
            if min(count.values()) >= k:
                best = max(best, j - i + 1)
    return best''',
  [(("count[colour] < k", "count[colour] <= k"), "off_by_one"), '''
def f(ribbon, k):
    count = Counter(ribbon)
    return sum(n for n in count.values() if n >= k)'''],
  ["Which colours can never be part of a good piece?", "Those that appear fewer than k times in the whole ribbon.", "Count the colours. If one is too rare, split the ribbon at it and solve every part in the same way. If no colour is too rare, the whole ribbon is good."],
  [["aabbbcaa", 2], ["abc", 2]], ["aabbb: c appears only once.", "No colour appears twice."],
  lambda: [["a", 1], ["a", 2], ["aaabb", 3], ["ababbc", 2], ["aabbcc", 3], ["bbaaacbd", 3]] + [[word(n, l), k] for n, l, k in ((8, "abc", 2), (15, "abcd", 3), (30, "abc", 8), (70, "abcde", 12), (9000, "abcdefgh", 1100))],
  ["1 <= len(ribbon) <= 10000", "1 <= k <= 100000"], "O(26 * n)", "O(n)")

E("minimum-changes-to-make-alternating-binary-string", "zebra-crossing-paint", "Paint the Zebra Crossing", "greedy", "sort-then-pick",
  "`stripes` is a text of 0 and 1. In one step you change one sign. Return the smallest number of steps until no two neighbours are equal.",
  '''
def f(stripes):
    # Count the differences to 0101...
    wrong = sum(int(sign) != i % 2 for i, sign in enumerate(stripes))
    # Each place that is right for one pattern is wrong for the other.
    return min(wrong, len(stripes) - wrong)''', '''
def f(stripes):
    n = len(stripes)
    patterns = (("01" * n)[:n], ("10" * n)[:n])
    return min(sum(a != b for a, b in zip(stripes, p)) for p in patterns)''',
  [(("min(wrong, len(stripes) - wrong)", "wrong"), "misread"), '''
def f(stripes):
    return sum(a == b for a, b in zip(stripes, stripes[1:]))'''],
  ["How many texts without equal neighbours are there for a given length?", "Only two: one starts with 0 and one with 1.", "Count how many places differ from 0101 and so on. The number for the other text is the length minus this count. Take the smaller one."],
  [["11010"], ["01"]], ["Compared with 01010, only the first sign is wrong.", "It is right already."],
  lambda: [["0"], ["00"], ["10"], ["1111"], ["0000"], ["0110"]] + [[word(n, "01")] for n in (5, 9, 20, 60, 9000)],
  ["1 <= len(stripes) <= 10000"], "O(n)", "O(1)")

E("h-index-ii", "sorted-likes-score", "The Fan Score, Sorted", "binary-search", "binary-search",
  "`likes` holds the likes of each of your songs, sorted from small to large. Your fan score is the largest number h for which at least h songs have at least h likes each. Return the fan score. The list is long, so use a method that looks at only a few entries.",
  '''
def f(likes):
    n = len(likes)
    low, high = 0, n
    while low < high:
        middle = (low + high) // 2
        # From here on there are n - middle songs.
        if likes[middle] >= n - middle:
            high = middle
        else:
            low = middle + 1
    return n - low''', '''
def f(likes):
    return max(h for h in range(len(likes) + 1) if sum(x >= h for x in likes) >= h)''',
  [(("likes[middle] >= n - middle", "likes[middle] > n - middle"), "off_by_one"), (("return n - low", "return likes[low] if low < n else 0"), "wrong_return")],
  ["How many songs have at least as many likes as the song at place i?", "n - i, because the list is sorted.", "Look for the first place i with likes[i] >= n - i. From there on, n - i songs have enough likes, and this is the score. The rule is false first and true later, so a binary search works."],
  [[[0, 2, 3, 6, 9]], [[0, 0]]], ["Three songs have at least 3 likes.", "No song has a like."],
  lambda: [[[0]], [[5]], [[1, 1]], [[1, 2, 100]], [[4, 4, 4, 4]], [[0, 1, 3, 5, 6]]] + [[sorted(ints(n, 0, m))] for n, m in ((4, 6), (9, 12), (25, 30), (90, 100), (9000, 10000))],
  ["1 <= len(likes) <= 100000", "0 <= likes[i] <= 1000000"], "O(log n)", "O(1)")

E("rotating-the-box", "tip-the-toy-box", "Tip the Toy Box", "arrays", "matrix-walk",
  "Look at a toy box from the side. It is a grid with `#` for a ball, `*` for a nail and `.` for an empty place. You turn the box by 90 degrees clockwise. Then every ball falls down until it lies on the floor, on a nail or on another ball. Nails do not move. Return the grid after that.",
  '''
def f(box):
    rows = []
    for row in box:
        row = row[:]
        # Falling down after the turn is the same as rolling to the right now.
        free = len(row) - 1
        for i in range(len(row) - 1, -1, -1):
            if row[i] == "*":
                free = i - 1
            elif row[i] == "#":
                row[i], row[free] = ".", "#"
                free -= 1
        rows.append(row)
    return [list(column) for column in zip(*rows[::-1])]''', '''
def f(box):
    n, m = len(box), len(box[0])
    new = [[box[n - 1 - c][r] for c in range(n)] for r in range(m)]
    moved = True
    while moved:
        moved = False
        for r in range(m - 1):
            for c in range(n):
                if new[r][c] == "#" and new[r + 1][c] == ".":
                    new[r][c], new[r + 1][c] = ".", "#"
                    moved = True
    return new''',
  [(("zip(*rows[::-1])", "zip(*rows)"), "misread"), (("                free = i - 1\n", "                pass\n"), "misread")],
  ["Can you let the balls move before you turn the box?", "Yes: down after the turn is right before it.", "In every row, walk from the right and remember the last free place. A nail sets it to the place before the nail. A ball moves there. At the end turn the grid: reverse the rows and swap rows and columns."],
  [[[["#", ".", "*", "."], ["#", "#", ".", "."]]], [[["#"]]]], ["In the first row the ball stops in front of the nail, in the second row both balls roll to the right.", "Nothing can move."],
  lambda: [[[["#", "."]]], [[["#"], ["."]]], [[["*", "#", "."]]]] + [[[[random.choice("##.*..") for _ in range(m)] for _ in range(n)]] for n, m in ((2, 4), (3, 3), (4, 6), (6, 4), (2, 12), (12, 12), (60, 60))],
  ["1 <= rows, columns <= 500"], "O(rows * columns)", "O(rows * columns)")

E("maximum-ascending-subarray-sum", "rising-tide-total", "The Best Rising Stretch", "arrays", "one-pass",
  "Return the largest sum of a piece of the list `tides` without gaps in which every number is larger than the one before. A single number is such a piece. All numbers are positive.",
  '''
def f(tides):
    best = total = tides[0]
    for before, now in zip(tides, tides[1:]):
        # Go on, or start a new stretch here.
        total = total + now if now > before else now
        best = max(best, total)
    return best''', '''
def f(tides):
    n = len(tides)
    return max(sum(tides[i:j]) for i in range(n) for j in range(i + 1, n + 1) if all(a < b for a, b in zip(tides[i:j], tides[i + 1:j])))''',
  [(("now > before", "now >= before"), "off_by_one"), (("    return best", "    return total"), "wrong_return")],
  ["When does a stretch end?", "As soon as a number is not larger than the one before.", "Carry the sum of the current stretch. If the next number is larger, add it, otherwise start again with this number. Keep the largest sum."],
  [[[4, 9, 11, 3, 20]], [[8, 8]]], ["4 + 9 + 11 = 24 beats 3 + 20.", "Equal numbers end the stretch."],
  lambda: [[[1]], [[1, 2]], [[2, 1]], [[10, 20, 30, 5, 10, 50]], [[100, 10, 1]]] + [[ints(n, 1, 30)] for n in (4, 8, 20, 50)] + [[ints(100, 1, 100)]],
  ["1 <= len(tides) <= 100", "1 <= tides[i] <= 100"], "O(n)", "O(1)")

def one_way(n, m):
    return [n, [list(p) for p in {tuple(sorted(random.sample(range(n), 2))) for _ in range(m)}]]

E("minimum-number-of-vertices-to-reach-all-nodes", "gossip-starting-points", "Whom Must You Tell?", "graphs", "graph-depth-first",
  "`n` friends have the numbers 0 to n - 1. `tells` holds pairs `[a, b]`: a passes every secret on to b. There are no circles. You want everybody to know a secret and may tell it to some friends yourself. Return the smallest group of friends whom you must tell, sorted by number. There is exactly one such group.",
  '''
def f(n, tells):
    hears = {b for _, b in tells}
    # Whoever hears it from nobody must hear it from you.
    return [friend for friend in range(n) if friend not in hears]''', '''
def f(n, tells):
    near = defaultdict(list)
    for a, b in tells:
        near[a].append(b)
    def reach(start):
        seen, stack = {start}, [start]
        while stack:
            for b in near[stack.pop()]:
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        return seen
    group = set(range(n))
    for friend in range(n):
        group -= reach(friend) - {friend}
    return sorted(group)''',
  [(("{b for _, b in tells}", "{a for a, _ in tells}"), "misread"), (("range(n) if", "range(1, n) if"), "off_by_one")],
  ["Who can never hear the secret from another friend?", "Those to whom nobody passes it on.", "Collect all friends who appear as b in a pair. Everybody else must be told. This is enough: without circles, every way back ends at such a friend."],
  [[5, [[0, 2], [4, 2], [2, 3]]], [2, [[1, 0]]]], ["Nobody tells 0, 1 and 4.", "1 tells 0."],
  lambda: [[2, []], [2, [[0, 1]]], [3, [[0, 1], [1, 2]]], [3, [[0, 2], [1, 2]]]] + [one_way(n, m) for n, m in ((4, 3), (6, 5), (9, 8), (20, 25), (50, 40), (60, 90), (2000, 3000))],
  ["2 <= n <= 100000", "0 <= len(tells) <= 100000"], "O(n + m)", "O(n)")

E("make-sum-divisible-by-p", "remove-short-piece-sum", "Remove the Shortest Piece", "hashing", "hash-lookup",
  "Remove one piece without gaps from the list so that the sum of the rest can be divided by `p`. The piece may be empty, but you may not remove the whole list. Return the smallest length of such a piece, or -1 if it is impossible.",
  '''
def f(numbers, p):
    need = sum(numbers) % p
    if need == 0:
        return 0
    # The last place at which each rest of the running sum was seen.
    last = {0: -1}
    shortest = len(numbers)
    rest = 0
    for i, number in enumerate(numbers):
        rest = (rest + number) % p
        before = (rest - need) % p
        if before in last:
            shortest = min(shortest, i - last[before])
        last[rest] = i
    return shortest if shortest < len(numbers) else -1''', '''
def f(numbers, p):
    n, total = len(numbers), sum(numbers)
    for size in range(n):
        if any((total - sum(numbers[i:i + size])) % p == 0 for i in range(n - size + 1)):
            return size
    return -1''',
  [(("shortest if shortest < len(numbers) else -1", "shortest"), "missed_empty"), (("    if need == 0:\n        return 0\n", ""), "missed_empty"), (("last = {0: -1}", "last = {}"), "wrong_start")],
  ["Which rest must the removed piece have?", "The same rest as the whole sum, when divided by p.", "Work with running sums modulo p. At each place you know the rest so far, and you need an earlier place whose rest is smaller by exactly the needed value. A dictionary with the last place of every rest finds the closest one."],
  [[[4, 1, 3, 7], 5], [[2, 2], 7]], ["The sum is 15, so nothing has to go.", "Removing one 2 leaves 2."],
  lambda: [[[1], 1], [[1], 2], [[3, 1, 4, 2], 6], [[6, 3, 5, 2], 9], [[1, 2, 3], 7], [[8, 32, 31, 18, 34, 20, 21, 13, 1, 27, 23, 22, 11, 15, 30, 4, 2], 148]] + [[ints(n, 1, 30), p] for n, p in ((5, 7), (8, 13), (15, 40), (40, 97), (80, 300))] + [[ints(9000, 1, 10**9), 999983]],
  ["1 <= len(numbers) <= 100000", "1 <= numbers[i], p <= 1000000000"], "O(n)", "O(n)")

def fresh(n): return (lambda t, v: [None if x is None else v.pop() for x in t])(tree(n), random.sample(range(1, 9 * n), n))

E("amount-of-time-for-binary-tree-to-be-infected", "rumour-through-the-tree", "A Rumour in the Tree", "trees", "tree-level-order",
  "All numbers in a binary tree are different. At minute 0 the node `start` knows a rumour. Every minute, each node that knows it tells its parent and its children. Return the number of minutes until the whole tree knows it.",
  '''
def f(root, start):
    near = defaultdict(list)
    stack = [root]
    while stack:
        node = stack.pop()
        for child in (node.left, node.right):
            if child:
                # The rumour travels in both directions.
                near[node.val].append(child.val)
                near[child.val].append(node.val)
                stack.append(child)
    seen, level, minutes = {start}, [start], -1
    while level:
        minutes += 1
        level = [other for value in level for other in near[value] if other not in seen]
        seen.update(level)
    return minutes''', '''
def f(root, start):
    longest = 0
    def look(node):
        # (height, distance to start or None)
        nonlocal longest
        if not node:
            return 0, None
        (a, da), (b, db) = look(node.left), look(node.right)
        if node.val == start:
            longest = max(a, b)
            return max(a, b) + 1, 0
        if da is not None:
            longest = max(longest, da + 1 + b)
            return a + 1, da + 1
        if db is not None:
            longest = max(longest, db + 1 + a)
            return b + 1, db + 1
        return max(a, b) + 1, None
    look(root)
    return longest''',
  [(("                near[child.val].append(node.val)\n", ""), "misread"), (("minutes = {start}, [start], -1", "minutes = {start}, [start], 0"), "off_by_one")],
  ["A node knows its children, but how does the rumour get to the parent?", "Write down all links in both directions first.", "Build a list of neighbours for every node. Then spread the rumour level by level from the start, and count the minutes until nobody new hears it."],
  [[[1, 5, 3, None, 4, 10, 6], 3], [[8], 8]], ["10, 6 and 1 hear it first, then 5, then 4.", "Everybody knows it at once."],
  lambda: [[[1, 2], 1], [[1, 2], 2], [[1, 2, 3], 2], [[1, 2, None, 3, None, 4], 3]] + [(lambda t: [t, random.choice([v for v in t if v is not None])])(fresh(n)) for n in (5, 8, 12, 25, 60, 90, 900)],
  ["1 <= number of nodes <= 100000"], "O(n)", "O(n)", kinds=N1)

# ---------------------------------------------------------------- 20 to 23, the best known ones
def wheel(n):
    a, k = sorted(ints(n, 1, 20)), r(0, n - 1)
    return [a[k:] + a[:k]]

E("check-if-array-is-sorted-and-rotated", "turned-book-shelf", "Was It Sorted Once?", "arrays", "one-pass",
  "Somebody may have taken a few numbers from the front of a sorted list and put them at the end, in the same order. Return True if `numbers` can come from a list sorted from small to large this way. Moving nothing is allowed, and numbers can repeat.",
  '''
def f(numbers):
    # In a circle, a sorted list falls at most once.
    falls = sum(numbers[i - 1] > numbers[i] for i in range(len(numbers)))
    return falls <= 1''', '''
def f(numbers):
    right = sorted(numbers)
    return any(numbers[i:] + numbers[:i] == right for i in range(len(numbers)))''',
  [(("range(len(numbers))", "range(1, len(numbers))"), "off_by_one"), '''
def f(numbers):
    return numbers == sorted(numbers)'''],
  ["Bend the list into a circle. How often does it fall from a number to a smaller one?", "At most once if it was sorted.", "Compare every number with the one before, and the first with the last. In Python numbers[-1] is the last one, so the loop from 0 does this by itself. More than one fall means False."],
  [[[6, 8, 2, 3, 5]], [[3, 1, 4, 2]]], ["2 3 5 6 8, with the last two at the front.", "It falls twice."],
  lambda: [[[1]], [[2, 1]], [[1, 2]], [[2, 1, 3]], [[1, 1, 1]], [[2, 3, 4, 1, 5]]] + [wheel(n) for n in (4, 7, 15, 60)] + [[ints(4, 1, 5)], [ints(6, 1, 3)], [ints(100, 1, 100)]],
  ["1 <= len(numbers) <= 100"], "O(n)", "O(1)")

E("ugly-number-ii", "only-two-three-five", "Built from 2, 3 and 5", "heap", "k-way-merge",
  "Look at the positive numbers that you can build by multiplying only 2, 3 and 5, as often as you like: 1, 2, 3, 4, 5, 6, 8, 9, 10, 12 and so on. 1 is the first one. Return the `n`-th of these numbers.",
  '''
def f(n):
    numbers = [1]
    # Each pointer shows the number that is multiplied next by 2, 3 or 5.
    two = three = five = 0
    while len(numbers) < n:
        following = min(numbers[two] * 2, numbers[three] * 3, numbers[five] * 5)
        numbers.append(following)
        # Move every pointer that fits, so that 6 = 2 * 3 = 3 * 2 comes only once.
        two += numbers[two] * 2 == following
        three += numbers[three] * 3 == following
        five += numbers[five] * 5 == following
    return numbers[-1]''', '''
def f(n):
    heap, seen = [1], {1}
    for _ in range(n):
        number = heappop(heap)
        for p in (2, 3, 5):
            if number * p not in seen:
                seen.add(number * p)
                heappush(heap, number * p)
    return number''',
  [(("while len(numbers) < n", "while len(numbers) <= n"), "off_by_one"), ('''
def f(n):
    numbers = [1]
    two = three = five = 0
    while len(numbers) < n:
        a, b, c = numbers[two] * 2, numbers[three] * 3, numbers[five] * 5
        following = min(a, b, c)
        numbers.append(following)
        if following == a:
            two += 1
        elif following == b:
            three += 1
        else:
            five += 1
    return numbers[-1]''', "wrong_duplicates")],
  ["Where does every such number come from?", "It is a smaller one of them times 2, 3 or 5.", "Keep the list so far and one pointer for each of 2, 3 and 5. The next number is the smallest of the three products. Move all pointers that give this product, so nothing appears twice. A heap with a set works too."],
  [[13], [4]], ["After 12 come 15, 16 and 18.", "1, 2, 3, 4."],
  lambda: [[n] for n in (1, 2, 5, 6, 7, 8, 10, 11, 25, 100, 1690)], ["1 <= n <= 1690"], "O(n)", "O(n)")

def calls(n):
    logs, stack, t, fid, open_ = [], [], 0, 0, 0
    while open_ < n or stack:
        if open_ < n and (not stack or random.random() < .55):
            f = r(0, max(0, n // 2)); stack.append(f); logs.append(f"{f}:start:{t}"); open_ += 1; t += r(0, 3)
        else:
            t += r(0, 2); logs.append(f"{stack.pop()}:end:{t}"); t += 1 + r(0, 1)
    return [n // 2 + 1, logs]

E("exclusive-time-of-functions", "one-cook-many-dishes", "One Cook, Many Dishes", "stack", "matching-stack",
  "A cook works on dishes 0 to `n - 1`, one at a time. `logs` holds texts like `2:start:5` and `2:end:9` in the order of time: dish 2 starts at the beginning of minute 5 and ends at the end of minute 9. If another dish starts in between, the first one waits until that one has ended. A dish can also start again while it is open. Return the list of the minutes that the cook really worked on each dish, without the time of dishes in between.",
  '''
def f(n, logs):
    minutes = [0] * n
    open_dishes = []
    before = 0
    for log in logs:
        dish, what, time = log.split(":")
        dish, time = int(dish), int(time)
        if what == "start":
            if open_dishes:
                minutes[open_dishes[-1]] += time - before
            open_dishes.append(dish)
            before = time
        else:
            # The end minute belongs to the dish, so add 1.
            minutes[open_dishes.pop()] += time - before + 1
            before = time + 1
    return minutes''', '''
def f(n, logs):
    result, stack = [0] * n, []
    for log in logs:
        dish, what, time = log.split(":")
        if what == "start":
            stack.append([int(time), 0])
        else:
            start, inside = stack.pop()
            length = int(time) - start + 1
            result[int(dish)] += length - inside
            if stack:
                stack[-1][1] += length
    return result''',
  [(("time - before + 1", "time - before"), "off_by_one"), (("            before = time + 1", "            before = time"), "off_by_one")],
  ["Which dish is the cook working on at any moment?", "The one that started last and is still open: the top of a stack.", "Remember the time of the last event. At a start, the time since then belongs to the dish on top of the stack. At an end, it belongs to this dish, and the end minute counts too. Then the dish below goes on."],
  [[2, ["0:start:0", "1:start:3", "1:end:4", "0:end:8"]], [1, ["0:start:2", "0:end:2"]]], ["Dish 0 has the minutes 0 to 2 and 5 to 8.", "One minute."],
  lambda: [[1, ["0:start:0", "0:start:2", "0:end:5", "0:end:6"]], [2, ["0:start:0", "0:end:0", "1:start:1", "1:end:1"]]] + [calls(n) for n in (2, 3, 4, 5, 6, 8, 12, 30, 40, 250)],
  ["1 <= n <= 100", "2 <= len(logs) <= 500"], "O(number of logs)", "O(number of logs)")

E("frog-jump", "frog-on-river-stones", "The Frog Crosses the River", "dynamic-programming", "state-dp",
  "Stones lie in a river at the places `stones`, sorted and starting with 0. The frog sits on the first stone, and its first jump must be exactly 1 long. If its last jump had the length k, the next one must be k - 1, k or k + 1 long, always forward. It may only land on stones. Return True if it can reach the last stone.",
  '''
def f(stones):
    # For each stone: the lengths of all jumps that can end there.
    jumps = {stone: set() for stone in stones}
    jumps[0].add(0)
    for stone in stones:
        for k in jumps[stone]:
            for size in (k - 1, k, k + 1):
                if size > 0 and stone + size in jumps:
                    jumps[stone + size].add(size)
    return bool(jumps[stones[-1]])''', '''
def f(stones):
    places = set(stones)
    seen, stack = set(), [(0, 0)]
    while stack:
        place, k = stack.pop()
        if place == stones[-1]:
            return True
        for size in (k - 1, k, k + 1):
            state = (place + size, size)
            if size > 0 and place + size in places and state not in seen:
                seen.add(state)
                stack.append(state)
    return False''',
  [(("(k - 1, k, k + 1)", "(k, k + 1)"), "misread"), '''
def f(stones):
    place, k = 0, 0
    while place != stones[-1]:
        for size in (k + 1, k, k - 1):
            if size > 0 and place + size in stones:
                place, k = place + size, size
                break
        else:
            return False
    return True'''],
  ["What decides where the frog can go next?", "The stone it sits on and the length of its last jump.", "For every stone collect the lengths of all jumps that can end there. Go through the stones in order. From each length k try k - 1, k and k + 1, and write the length to the stone where the jump lands."],
  [[[0, 1, 2, 4, 7, 9]], [[0, 1, 4, 5]]], ["Jumps of 1, 1, 2, 3 and 2.", "From 1 the frog can jump at most 2."],
  lambda: [[[0, 1]], [[0, 2]], [[0, 1, 3]], [[0, 1, 3, 5, 6, 8, 12, 17]], [[0, 1, 2, 3, 4, 8, 9, 11]]] + [[[0, 1] + sorted(random.sample(range(2, m), n))] for n, m in ((4, 9), (7, 12), (12, 20), (25, 40), (50, 75))] + [[list(range(900))], [list(range(700)) + [5000]]],
  ["2 <= len(stones) <= 2000", "stones[0] == 0"], "O(n * n)", "O(n * n)")

E("sum-of-subarray-ranges", "spread-of-all-pieces", "The Spread of All Pieces", "stack", "monotonic-stack",
  "The spread of a piece without gaps is its largest number minus its smallest one. Return the sum of the spreads of all pieces of the list.",
  '''
def f(numbers):
    def total(values):
        # The sum of the largest value of every piece.
        result, stack = 0, []
        for i, value in enumerate([*values, inf]):
            while stack and values[stack[-1]] < value:
                middle = stack.pop()
                left = stack[-1] if stack else -1
                # So many pieces have this value as their largest one.
                result += values[middle] * (middle - left) * (i - middle)
            stack.append(i)
        return result
    # The smallest value is the largest one with the sign turned.
    return total(numbers) + total([-number for number in numbers])''', '''
def f(numbers):
    spread = 0
    for i in range(len(numbers)):
        low = high = numbers[i]
        for number in numbers[i + 1:]:
            low, high = min(low, number), max(high, number)
            spread += high - low
    return spread''',
  [(("(middle - left) * (i - middle)", "(i - left - 1)"), "misread"), (("return total(numbers) + total([-number for number in numbers])", "return total(numbers)"), "misread")],
  ["The simple way tries every start and carries the smallest and largest number. How can you count faster?", "Ask for each number: in how many pieces is it the largest?", "The simple way takes n * n steps. The fast way finds, with a stack, how far each number reaches to the left and right as the largest one. The number of pieces is the product of both distances. Do the same for the smallest numbers and subtract."],
  [[[4, 1, 3]], [[5, 5]]], ["4 1 has 3, 1 3 has 2, and 4 1 3 has 3.", "No spread."],
  lambda: [[[1]], [[1, 2]], [[1, 2, 3]], [[1, 3, 3]], [[4, -2, -3, 4, 1]]] + [[ints(n, -20, 20)] for n in (5, 9, 20, 60)] + [[ints(9000, -10**6, 10**6)]],
  ["1 <= len(numbers) <= 10000"], "O(n)", "O(n)")

E("minimum-domino-rotations-for-equal-row", "turn-dominoes-same-row", "One Number in a Row", "greedy", "sort-then-pick",
  "Dominoes stand in a row. `top[i]` and `bottom[i]` are the two numbers of domino i, from 1 to 6. You may turn a domino, which swaps its two numbers. Return the smallest number of turns so that all numbers in the top row are equal or all numbers in the bottom row are equal. If this is impossible, return -1.",
  '''
def f(top, bottom):
    fewest = inf
    # The common number must be on the first domino.
    for number in (top[0], bottom[0]):
        if all(number in pair for pair in zip(top, bottom)):
            n = len(top)
            fewest = min(fewest, n - top.count(number), n - bottom.count(number))
    return fewest if fewest < inf else -1''', '''
def f(top, bottom):
    results = []
    for row, other in ((top, bottom), (bottom, top)):
        for number in range(1, 7):
            turns = 0
            for a, b in zip(row, other):
                if a != number:
                    if b != number:
                        break
                    turns += 1
            else:
                results.append(turns)
    return min(results, default=-1)''',
  [(("(top[0], bottom[0])", "(top[0],)"), "misread"), ((", n - bottom.count(number)", ""), "misread")],
  ["Which numbers can fill a whole row?", "Only one of the two on the first domino.", "Test both numbers of the first domino. Every domino must show the number on one of its sides. Then count how many dominoes must be turned for the top row and how many for the bottom row, and take the smaller count."],
  [[[4, 6, 4, 1], [2, 4, 3, 4]], [[1, 2], [3, 4]]], ["Turn the second and the last domino to get 4 on top.", "No number is on both dominoes."],
  lambda: [[[1, 1], [1, 1]], [[1, 2], [2, 1]], [[2, 1, 2, 4, 2, 2], [5, 2, 6, 2, 3, 2]], [[3, 5, 1, 2, 3], [3, 6, 3, 3, 4]], [[1, 2], [2, 3]]] + [(lambda rows: [[p[0] for p in rows], [p[1] for p in rows]])([random.sample(p, 2) for p in ([5, r(1, 6)] for _ in range(n))]) for n in (3, 5, 9, 20, 60, 9000)] + [[ints(4, 1, 3), ints(4, 1, 3)]],
  ["2 <= len(top) == len(bottom) <= 20000"], "O(n)", "O(1)")

E("find-kth-bit-in-nth-binary-string", "folded-paper-creases", "Fold the Paper Strip", "others", "bit-tricks",
  "Row 1 is the text `0`. Every next row is the row before, then a `1`, then the row before with all signs turned round (0 becomes 1) and written backwards. So row 2 is `011`. Return the `k`-th sign of row `n` as a text, counted from 1.",
  '''
def f(n, k):
    turned = False
    while True:
        middle = 1 << (n - 1)
        if k == middle:
            # The middle is 1, but row 1 has only a 0.
            bit = 0 if n == 1 else 1
            return str(bit ^ turned)
        if k > middle:
            # The right half is the left half backwards and turned round.
            k = 2 * middle - k
            turned = not turned
        n -= 1''', '''
def f(n, k):
    row = [0]
    while len(row) < k:
        row = row + [1] + [1 - bit for bit in reversed(row)]
    return str(row[k - 1])''',
  [(("            turned = not turned\n", ""), "misread"), (("bit = 0 if n == 1 else 1", "bit = 1"), "missed_empty")],
  ["In which of three parts is place k?", "Left half, middle or right half.", "The middle of row n is place 2 to the power of n - 1, and it is always 1 except in row 1. For a place on the right, look at the mirrored place on the left and turn the answer round. Every step makes the row shorter."],
  [[3, 5], [2, 1]], ["Row 3 is 0111001.", "Row 2 is 011."],
  lambda: [[1, 1], [2, 2], [2, 3], [3, 1], [3, 4], [3, 6], [3, 7], [4, 11], [10, 700], [16, 40000], [20, 2**20 - 1], [18, r(1, 2**18 - 1)]],
  ["1 <= n <= 20", "1 <= k <= 2 to the power of n, minus 1"], "O(n)", "O(1)")

E("valid-number", "is-it-a-real-number", "Is This a Number?", "others", "simulation",
  "Return True if `text` is a valid number. A valid number has an optional sign `+` or `-`, then digits that may contain one dot, with at least one digit before or after the dot. After that an exponent may follow: `e` or `E`, an optional sign and at least one digit, without a dot. So `-.5` and `2e10` are valid, `.` and `3e1.5` are not. Nothing else is allowed, no spaces either.",
  '''
def f(text):
    digit = dot = exponent = False
    for i, c in enumerate(text):
        if c.isdigit():
            digit = True
        elif c in "+-":
            # A sign may stand only at the start or right behind the e.
            if i > 0 and text[i - 1] not in "eE":
                return False
        elif c == ".":
            if dot or exponent:
                return False
            dot = True
        elif c in "eE":
            if exponent or not digit:
                return False
            # The exponent needs digits of its own.
            exponent, digit = True, False
        else:
            return False
    return digit''', '''
def f(text):
    return bool(re.fullmatch(r"[+-]?([0-9]+[.]?[0-9]*|[.][0-9]+)([eE][+-]?[0-9]+)?", text))''',
  [(("exponent, digit = True, False", "exponent = True"), "misread"), (("if dot or exponent:", "if dot:"), "misread"), (("            if i > 0 and text[i - 1] not in \"eE\":\n                return False", "            pass"), "misread")],
  ["Which signs are possible, and what must have come before each of them?", "Go sign by sign and remember three facts: digit seen, dot seen, exponent seen.", "A digit is always fine. A sign must be first or follow an e. A dot may come once and not after an e. An e may come once and needs a digit before it, and afterwards a new digit is needed. At the end a digit must have been seen."],
  [["-12.5e+3"], ["7e"]], ["Sign, digits with a dot, and an exponent with a sign.", "The exponent has no digits."],
  lambda: [["0"], ["."], [".5"], ["5."], ["+.8"], ["e3"], ["1e1.5"], ["--2"], ["2-"], ["1E9"], ["1e5e"], ["+-3"], ["abc"], ["6e-1"], ["1.2.3"], ["+"], ["4e+"], [".e1"], ["46.e3"], ["Infinity"]],
  ["1 <= len(text) <= 100"], "O(n)", "O(1)")

E("maximum-number-of-events-that-can-be-attended", "festival-day-planner", "The Festival Planner", "heap", "event-sweep",
  "`shows[i]` is `[first, last]`: show i can be visited on any one day from first to last. You can visit only one show per day. Return the largest number of shows that you can visit.",
  '''
def f(shows):
    shows = sorted(shows)
    ends = []
    day = i = visited = 0
    while i < len(shows) or ends:
        if not ends:
            # Nothing is open, so jump to the next show.
            day = max(day, shows[i][0])
        while i < len(shows) and shows[i][0] <= day:
            heappush(ends, shows[i][1])
            i += 1
        # Visit the show that ends first.
        if heappop(ends) >= day:
            visited += 1
            day += 1
    return visited''', '''
def f(shows):
    # Match days to shows and change earlier choices if that helps.
    show_of = {}
    def place(s, tried):
        for day in range(shows[s][0], shows[s][1] + 1):
            if day not in tried:
                tried.add(day)
                if day not in show_of or place(show_of[day], tried):
                    show_of[day] = s
                    return True
        return False
    return sum(place(s, set()) for s in range(len(shows)))''',
  ['''
def f(shows):
    day = visited = 0
    for first, last in sorted(shows):
        day = max(day + 1, first) if visited else first
        if day <= last:
            visited += 1
        else:
            day -= 1
    return visited'''],
  ["Several shows are open today. Which one should you visit?", "The one that ends first, because the others can wait.", "Go through the days. Put the last day of every show that has started into a heap. Each day take the smallest one. If it is already over, throw it away, otherwise visit it and go to the next day."],
  [[[[1, 4], [1, 1], [2, 2], [2, 3]]], [[[5, 5], [5, 5]]]], ["Days 1, 2, 3 and then the first show on day 4.", "Only one of them on day 5."],
  lambda: [[[[1, 1]]], [[[1, 2], [1, 2], [1, 2]]], [[[1, 5], [1, 5], [1, 5], [2, 3], [2, 3]]], [[[1, 10], [2, 2], [2, 2], [2, 2]]]] + [[[(lambda a: [a, a + r(0, w)])(r(1, m)) for _ in range(n)]] for n, m, w in ((4, 4, 2), (7, 6, 4), (12, 9, 5), (30, 20, 9), (60, 40, 20))] + [[[(lambda a: [a, a + r(0, 900)])(r(1, 6000)) for _ in range(5000)]]],
  ["1 <= len(shows) <= 100000", "1 <= first <= last <= 100000"], "O(n log n)", "O(n)")

E("maximum-gap", "widest-gap-on-shelf", "The Widest Gap", "arrays", "one-pass",
  "Imagine the list sorted from small to large. Return the largest difference between two neighbours in this order. With fewer than two numbers, return 0. A solution without full sorting is possible: it uses buckets.",
  '''
def f(numbers):
    low, high = min(numbers), max(numbers)
    if low == high:
        return 0
    # With this width, the largest gap can never lie inside one bucket.
    width = max(1, (high - low) // (len(numbers) - 1))
    buckets = {}
    for number in numbers:
        i = (number - low) // width
        a, b = buckets.get(i, (number, number))
        buckets[i] = min(a, number), max(b, number)
    widest, before = 0, low
    for i in sorted(buckets):
        a, b = buckets[i]
        widest = max(widest, a - before)
        before = b
    return widest''', '''
def f(numbers):
    row = sorted(numbers)
    return max((b - a for a, b in zip(row, row[1:])), default=0)''',
  ['''
def f(numbers):
    return max((abs(b - a) for a, b in zip(numbers, numbers[1:])), default=0)''', (("widest = max(widest, a - before)", "widest = max(widest, b - a)"), "misread")],
  ["How large must the largest gap be at least?", "At least the average gap: (highest - lowest) / (n - 1).", "Sorting is the simple way. For the fast way, put the numbers into buckets with the width of the average gap. Then the largest gap lies between two buckets, so for each bucket you only need its smallest and largest number."],
  [[[4, 19, 8, 11, 30]], [[7]]], ["Sorted: 4 8 11 19 30, and 30 - 19 = 11.", "One number has no neighbour."],
  lambda: [[[1, 1]], [[1, 100]], [[3, 6, 9, 1]], [[1, 1, 1, 5]], [[0, 0, 10, 10]]] + [[ints(n, 0, m)] for n, m in ((4, 20), (8, 60), (20, 100), (60, 9000), (90, 90))] + [[ints(9000, 0, 10**9)]],
  ["1 <= len(numbers) <= 100000", "0 <= numbers[i] <= 1000000000"], "O(n)", "O(n)")

E("number-of-dice-rolls-with-target-sum", "dice-sum-ways", "How Many Ways to Roll It?", "dynamic-programming", "knapsack",
  "You roll `n` dice, one after the other. Every die has the numbers 1 to `k`. Return the number of ways to roll exactly the sum `target`, modulo 1000000007. The order of the dice counts.",
  '''
def f(n, k, target):
    # ways[s] is the number of ways to get the sum s with the dice so far.
    ways = [1] + [0] * target
    for _ in range(n):
        new = [0] * (target + 1)
        for total in range(1, target + 1):
            new[total] = sum(ways[max(0, total - k):total]) % 1000000007
        ways = new
    return ways[target]''', '''
def f(n, k, target):
    @cache
    def go(left, rest):
        if left == 0:
            return int(rest == 0)
        return sum(go(left - 1, rest - face) for face in range(1, min(k, rest) + 1))
    return go(n, target) % (10**9 + 7)''',
  [(("ways[max(0, total - k):total]", "ways[max(0, total - k + 1):total + 1]"), "off_by_one"), (("        ways = new\n", "        ways = [a + b for a, b in zip(ways, new)]\n"), "misread")],
  ["If the last die shows 4, what must the others show?", "target - 4. So add up the ways over all faces.", "Start with no dice: one way for the sum 0. For each die, the new number of ways for a sum is the sum of the old values for sum - 1 to sum - k. Take everything modulo."],
  [[2, 6, 9], [1, 4, 5]], ["3 + 6, 4 + 5, 5 + 4 and 6 + 3.", "One die reaches at most 4."],
  lambda: [[1, 6, 3], [2, 6, 7], [2, 5, 10], [3, 2, 2], [3, 4, 7], [5, 3, 9], [4, 6, 24], [10, 6, 35], [15, 9, 80], [30, 30, 500], [30, 30, 1000]],
  ["1 <= n, k <= 30", "1 <= target <= 1000"], "O(n * k * target)", "O(target)")

E("longest-univalue-path", "same-colour-tree-walk", "The Longest Walk in One Colour", "trees", "tree-depth-first",
  "Return the length of the longest walk in a binary tree on which all nodes have the same number. A walk goes along links, never uses a node twice and does not have to pass the root. Its length is the number of links.",
  '''
def f(root):
    longest = 0
    def down(node):
        # The longest walk of equal numbers that goes down from this node.
        nonlocal longest
        if not node:
            return 0
        left, right = down(node.left), down(node.right)
        left = left + 1 if node.left and node.left.val == node.val else 0
        right = right + 1 if node.right and node.right.val == node.val else 0
        # At this node the walk may bend.
        longest = max(longest, left + right)
        return max(left, right)
    down(root)
    return longest''', '''
def f(root):
    if not root:
        return 0
    def arm(node, value):
        return 1 + max(arm(node.left, value), arm(node.right, value)) if node and node.val == value else 0
    here = arm(root.left, root.val) + arm(root.right, root.val)
    return max(here, f(root.left), f(root.right))''',
  [(("return max(left, right)", "return left + right"), "misread"), (("longest = max(longest, left + right)", "longest = max(longest, left, right)"), "misread")],
  ["At its highest node, a walk can go down on both sides. What does the parent need from this node?", "Only the longer side, because the walk cannot split.", "Let the function return the longest walk of equal numbers going down. It grows by 1 if the child has the same number, otherwise it is 0. Compare left + right with the best value, but return only the larger one."],
  [[[4, 4, 4, 4, 1, None, 4]], [[1, 2, 3]]], ["Four links lead from the lowest 4 on the left over the root to the lowest one on the right.", "All numbers are different."],
  lambda: [[[]], [[1]], [[1, 1]], [[5, 4, 5, 1, 1, None, 5]], [[1, 4, 5, 4, 4, None, 5]]] + [[tree(n, 1, m)] for n, m in ((6, 2), (10, 2), (20, 2), (60, 2), (900, 1), (900, 2))],
  ["0 <= number of nodes <= 10000"], "O(n)", "O(height)", kinds=T)

E("permutation-sequence", "kth-order-of-friends", "The k-th Order", "others", "number-theory",
  "Write the digits 1 to `n` in every possible order, and sort these numbers from small to large. Return the `k`-th one as a text, counted from 1.",
  '''
def f(n, k):
    digits = [str(d) for d in range(1, n + 1)]
    k -= 1
    result = ""
    for left in range(n - 1, -1, -1):
        # Each first digit stands in front of left! numbers.
        i, k = divmod(k, math.factorial(left))
        result += digits.pop(i)
    return result''', '''
def f(n, k):
    return "".join(map(str, next(islice(permutations(range(1, n + 1)), k - 1, None))))''',
  [(("digits.pop(i)", "digits[i]"), "changed_while_looping"), '''
def f(n, k):
    return "".join(map(str, range(1, n + 1)))'''],
  ["How many orders start with the digit 1?", "(n - 1)!, and equally many with every other digit.", "Count from 0. Divide k by (n - 1)!: the result tells you which digit is first, and the rest goes on with the digits that are left. Remove each digit after you used it."],
  [[4, 15], [3, 1]], ["Six orders start with 1 and six with 2. The third one with 3 is 3214.", "123 is the smallest."],
  lambda: [[1, 1], [2, 1], [2, 2], [3, 3], [3, 6], [4, 9], [5, 120], [6, 333], [8, 40000], [9, 362880], [9, r(1, 300000)]],
  ["1 <= n <= 9", "1 <= k <= n!"], "O(n * n)", "O(n)")

E("arithmetic-slices", "even-steps-pieces", "Pieces with Even Steps", "dynamic-programming", "linear-dp",
  "A piece of the list without gaps is even if it has at least three numbers and the difference between neighbours is the same everywhere. Return the number of even pieces.",
  '''
def f(numbers):
    total = ending = 0
    for i in range(2, len(numbers)):
        if numbers[i] - numbers[i - 1] == numbers[i - 1] - numbers[i - 2]:
            # All pieces that ended one place earlier go on, and one new one starts.
            ending += 1
            total += ending
        else:
            ending = 0
    return total''', '''
def f(numbers):
    n = len(numbers)
    return sum(len({b - a for a, b in zip(numbers[i:j], numbers[i + 1:j])}) == 1 for i in range(n) for j in range(i + 3, n + 1))''',
  [(("total += ending", "total += 1"), "misread"), (("            ending = 0", "            pass"), "pointer_not_moved")],
  ["If a piece can be made one number longer, how many new pieces end there?", "One more than at the place before.", "Compare the last two differences at each place. If they are equal, the number of even pieces that end here is one more than before, otherwise 0. Add these numbers."],
  [[[2, 5, 8, 11, 11]], [[1, 2]]], ["2 5 8, 5 8 11 and 2 5 8 11.", "The list is too short."],
  lambda: [[[1]], [[1, 2, 3]], [[7, 7, 7, 7]], [[1, 2, 4]], [[1, 3, 5, 4, 3, 2]]] + [[ints(n, 1, m)] for n, m in ((6, 3), (12, 3), (30, 2), (60, 4))] + [[list(range(5000))]],
  ["1 <= len(numbers) <= 5000", "-1000 <= numbers[i] <= 5000"], "O(n)", "O(1)")

E("partition-to-k-equal-sum-subsets", "equal-backpacks", "Equally Heavy Backpacks", "backtracking", "constraint-search",
  "Put all `weights` into exactly `k` backpacks so that every backpack has the same total weight. Return True if it is possible, otherwise False. All weights are positive.",
  '''
def f(weights, k):
    goal, rest = divmod(sum(weights), k)
    weights = sorted(weights, reverse=True)
    if rest or weights[0] > goal:
        return False
    bags = [0] * k
    def pack(i):
        if i == len(weights):
            return True
        for b in range(k):
            if bags[b] + weights[i] <= goal:
                bags[b] += weights[i]
                if pack(i + 1):
                    return True
                bags[b] -= weights[i]
            # All empty bags are alike, so trying one of them is enough.
            if bags[b] == 0:
                break
        return False
    return pack(0)''', '''
def f(weights, k):
    total, n = sum(weights), len(weights)
    if total % k:
        return False
    goal = total // k
    # fill[used] is the weight in the current bag after using this set of things.
    fill = {0: 0}
    for used in range(1 << n):
        if used in fill:
            for i, w in enumerate(weights):
                if not used >> i & 1 and fill[used] + w <= goal:
                    fill[used | 1 << i] = (fill[used] + w) % goal
    return (1 << n) - 1 in fill''',
  ['''
def f(weights, k):
    return sum(weights) % k == 0 and max(weights) <= sum(weights) // k''', '''
def f(weights, k):
    if sum(weights) % k:
        return False
    goal, bags = sum(weights) // k, [0] * k
    for w in sorted(weights, reverse=True):
        b = next((b for b in range(k) if bags[b] + w <= goal), None)
        if b is None:
            return False
        bags[b] += w
    return True'''],
  ["How heavy must each backpack be?", "The total divided by k. If this is no whole number, it is impossible.", "Put the heaviest things in first. For each thing try every backpack that has room, and take it out again if the rest does not work. If a thing does not work in an empty backpack, the other empty ones will not help either."],
  [[[6, 3, 5, 4, 2, 4], 3], [[5, 5, 5, 1], 2]], ["6 + 2, 5 + 3 and 4 + 4.", "The total is 16, but 8 cannot be reached."],
  lambda: [[[1], 1], [[1, 1], 2], [[1, 2], 2], [[4, 3, 2, 3, 5, 2, 1], 4], [[2, 2, 2, 3, 3], 2], [[10, 1, 1], 2], [[6, 6, 4, 4, 4, 3, 3, 3, 3], 2]] + [[ints(n, 1, 9), k] for n, k in ((5, 2), (7, 3), (9, 3), (10, 2))] + [[[3, 3, 3, 3, 2, 2, 2, 2, 5, 5, 5, 5], 4]],
  ["1 <= k <= len(weights) <= 16", "1 <= weights[i] <= 10000"], "O(k to the power of n) at worst", "O(n)")

E("number-of-ways-to-arrive-at-destination", "count-fastest-routes", "How Many Fastest Routes?", "graphs", "dijkstra",
  "A city has `n` crossings, 0 to n - 1. `streets` holds `[a, b, minutes]` for streets that can be used in both directions. You drive from crossing 0 to crossing n - 1 and want the shortest total time. Return the number of different routes with this time, modulo 1000000007. Every crossing can be reached, and there is at most one street between two crossings.",
  '''
def f(n, streets):
    near = defaultdict(list)
    for a, b, minutes in streets:
        near[a].append((b, minutes))
        near[b].append((a, minutes))
    best, ways = [0] + [inf] * (n - 1), [1] + [0] * (n - 1)
    heap = [(0, 0)]
    while heap:
        time, a = heappop(heap)
        if time > best[a]:
            continue
        for b, minutes in near[a]:
            if time + minutes < best[b]:
                best[b], ways[b] = time + minutes, ways[a]
                heappush(heap, (best[b], b))
            elif time + minutes == best[b]:
                # Another way that is just as fast.
                ways[b] = (ways[b] + ways[a]) % 1000000007
    return ways[-1]''', '''
def f(n, streets):
    d = [0] + [inf] * (n - 1)
    for _ in range(n):
        for a, b, t in streets:
            d[b], d[a] = min(d[b], d[a] + t), min(d[a], d[b] + t)
    ways = [1] + [0] * (n - 1)
    for x in sorted(range(n), key=lambda x: d[x])[1:]:
        for a, b, t in streets:
            if b == x and d[a] + t == d[x]:
                ways[x] += ways[a]
            if a == x and d[b] + t == d[x]:
                ways[x] += ways[b]
    return ways[-1] % (10**9 + 7)''',
  [(("ways[b] = (ways[b] + ways[a]) % 1000000007", "ways[b] += 1"), "misread"), (("best[b], ways[b] = time + minutes, ways[a]", "best[b], ways[b] = time + minutes, 1"), "misread")],
  ["Dijkstra finds the shortest time. What else must you carry?", "For each crossing, the number of fastest routes to it.", "When you find a faster way to a crossing, take over the number of ways from where you came. When you find an equally fast one, add the number. Crossings leave the heap in the order of time, so the numbers are complete when you use them."],
  [[4, [[0, 1, 2], [0, 2, 3], [1, 3, 4], [2, 3, 3], [1, 2, 1]]], [2, [[0, 1, 5]]]], ["0 1 3, 0 2 3 and 0 1 2 3 all take 6 minutes.", "Only one street."],
  lambda: [[1, []], [3, [[0, 1, 1], [1, 2, 1], [0, 2, 2]]], [3, [[0, 1, 1], [1, 2, 1], [0, 2, 3]]], [5, [[0, 1, 1], [0, 2, 1], [1, 3, 1], [2, 3, 1], [3, 4, 1]]]] + [(lambda e: [n, [[a, b, r(1, m)] for a, b in e]])({(r(0, i - 1), i) for i in range(1, n)} | {tuple(sorted(random.sample(range(n), 2))) for _ in range(k)}) for n, k, m in ((4, 3, 2), (5, 6, 2), (7, 10, 3), (10, 20, 3), (20, 50, 4), (30, 90, 5), (180, 2500, 9))],
  ["1 <= n <= 200", "1 <= minutes <= 1000000000"], "O(m log n)", "O(n + m)")

E("remove-covered-intervals", "hidden-paper-strips", "Strips Hidden by Others", "arrays", "intervals",
  "Paper strips lie on a line, and `strips[i]` is `[start, end]`. A strip is hidden if another single strip starts at the same place or earlier and ends at the same place or later. All strips are different. Return the number of strips that are not hidden.",
  '''
def f(strips):
    visible = farthest = 0
    # With the same start, the longer strip comes first.
    for start, end in sorted(strips, key=lambda s: (s[0], -s[1])):
        if end > farthest:
            visible += 1
            farthest = end
    return visible''', '''
def f(strips):
    return sum(not any(c <= a and b <= d and [a, b] != [c, d] for c, d in strips) for a, b in strips)''',
  [(("(s[0], -s[1])", "(s[0], s[1])"), "wrong_order"), (("end > farthest", "end >= farthest"), "off_by_one")],
  ["If you sort by the start, which strips can hide the next one?", "Only earlier ones. And of those only the one that reaches farthest matters.", "Sort by the start, and with equal starts the longer strip first. Carry the farthest end so far. A strip that does not reach beyond it is hidden."],
  [[[[2, 9], [3, 6], [1, 4], [5, 11]]], [[[1, 4], [1, 7]]]], ["Only 3 to 6 lies inside another strip.", "The shorter one is hidden."],
  lambda: [[[[1, 2]]], [[[1, 4], [2, 4]]], [[[1, 2], [3, 4]]], [[[1, 9], [2, 8], [3, 7]]], [[[3, 10], [4, 10], [5, 11]]]] + [[[list(t) for t in {(lambda a: (a, a + r(1, w)))(r(0, m)) for _ in range(n)}]] for n, m, w in ((4, 9, 6), (8, 20, 12), (20, 40, 20), (60, 90, 30), (4000, 10**5, 5000))],
  ["1 <= len(strips) <= 10000", "0 <= start < end"], "O(n log n)", "O(n)")

E("pseudo-palindromic-paths-in-a-binary-tree", "mirror-paths-to-leaves", "Paths That Can Become Mirrors", "trees", "tree-depth-first",
  "Every node of a binary tree holds a digit from 1 to 9. Look at each way from the root to a leaf. It counts if its digits can be put into an order that reads the same from both sides. Return the number of such ways.",
  '''
def f(root):
    def count(node, odd):
        if not node:
            return 0
        # Each bit says if this digit came an odd number of times.
        odd ^= 1 << node.val
        if not node.left and not node.right:
            # At most one digit may be left without a partner.
            return int(odd & (odd - 1) == 0)
        return count(node.left, odd) + count(node.right, odd)
    return count(root, 0)''', '''
def f(root):
    good, stack = 0, [(root, ())]
    while stack:
        node, path = stack.pop()
        path += (node.val,)
        children = [c for c in (node.left, node.right) if c]
        stack += [(c, path) for c in children]
        if not children:
            good += sum(n % 2 for n in Counter(path).values()) <= 1
    return good''',
  [(("int(odd & (odd - 1) == 0)", "int(odd == 0)"), "misread"), (("odd ^= 1 << node.val", "odd |= 1 << node.val"), "misread")],
  ["When can digits be arranged as a mirror?", "If at most one digit appears an odd number of times.", "Walk down and carry one bit for each digit, turned round every time the digit appears. At a leaf at most one bit may be 1. The trick x & (x - 1) == 0 tests exactly this."],
  [[[4, 1, 4, 1, 4, None, 7]], [[9]]], ["4 1 1 and 4 1 4 work, 4 4 7 works too.", "One digit is always a mirror."],
  lambda: [[[1, 2]], [[1, 1]], [[2, 3, 1, 3, 1, None, 1]], [[2, 1, 1, 1, 3, None, None, None, None, None, 1]]] + [[tree(n, 1, m)] for n, m in ((6, 2), (9, 3), (15, 3), (40, 4), (90, 9), (900, 4))],
  ["1 <= number of nodes <= 100000", "1 <= value <= 9"], "O(n)", "O(height)", kinds=T)

E("smallest-string-starting-from-leaf", "leaf-to-root-words", "Words from Leaf to Root", "trees", "tree-depth-first",
  "Every node of a binary tree holds a number from 0 to 25, which stands for a letter from a to z. Read the letters from each leaf up to the root. Return the word that comes first in a dictionary. If one word starts with another, the shorter one comes first.",
  '''
def f(root):
    best = None
    def visit(node, below):
        nonlocal best
        if not node:
            return
        # The word is read upwards, so the new letter goes in front.
        word = chr(97 + node.val) + below
        if not node.left and not node.right and (best is None or word < best):
            best = word
        visit(node.left, word)
        visit(node.right, word)
    visit(root, "")
    return best''', '''
def f(root):
    found, stack = [], [(root, [])]
    while stack:
        node, path = stack.pop()
        path = path + [node.val]
        children = [c for c in (node.left, node.right) if c]
        if not children:
            found.append(path[::-1])
        stack += [(c, path) for c in children]
    return "".join(chr(97 + v) for v in min(found))''',
  [(("chr(97 + node.val) + below", "below + chr(97 + node.val)"), "misread"), '''
def f(root):
    if not root:
        return ""
    sides = [f(c) for c in (root.left, root.right) if c]
    return (min(sides) if sides else "") + chr(97 + root.val)'''],
  ["Is it enough to take the smaller word of the left and right side at each node?", "No. ab is smaller than abc, but with a z behind both, abz is larger than abcz.", "Carry the whole word down to the leaves and compare only there. Put every new letter in front, because the word is read from the leaf upwards."],
  [[[25, 1, 0, 3]], [[2]]], ["The words are dbz and az.", "Only c."],
  lambda: [[[0, 1]], [[0, 1, 2]], [[25, 1, 3, 1, 3, 0, 2]], [[2, 2, 1, None, 1, 0, None, 0]], [[25, 1, None, 0, 0, 1, None, None, None, 0]]] + [[tree(n, 0, m)] for n, m in ((6, 2), (10, 2), (20, 1), (60, 3), (400, 25))],
  ["1 <= number of nodes <= 8500"], "O(n * height)", "O(height)", kinds=T)

E("minimum-ascii-delete-sum-for-two-strings", "cheapest-letter-erasing", "The Cheapest Way to Match", "dynamic-programming", "two-text-dp",
  "Two words shall become equal. You may only erase letters, and erasing a letter costs its ASCII code, for example 97 for a and 98 for b. Return the smallest total cost.",
  '''
def f(a, b):
    # row[j] is the cost to match the part of a so far with the first j letters of b.
    row = [0]
    for y in b:
        row.append(row[-1] + ord(y))
    for x in a:
        new = [row[0] + ord(x)]
        for j, y in enumerate(b, 1):
            if x == y:
                new.append(row[j - 1])
            else:
                new.append(min(row[j] + ord(x), new[-1] + ord(y)))
        row = new
    return row[-1]''', '''
def f(a, b):
    @cache
    def keep(i, j):
        if i == len(a) or j == len(b):
            return 0
        if a[i] == b[j]:
            return ord(a[i]) + keep(i + 1, j + 1)
        return max(keep(i + 1, j), keep(i, j + 1))
    return sum(map(ord, a + b)) - 2 * keep(0, 0)''',
  [(("min(row[j] + ord(x), new[-1] + ord(y))", "min(row[j], new[-1]) + 97"), "misread"), (("new = [row[0] + ord(x)]", "new = [0]"), "wrong_start")],
  ["The same table as for the edit distance helps. What is different?", "Only erasing is allowed, and each letter has its own price.", "Work out the cheapest cost for every pair of beginnings. Equal letters cost nothing. Otherwise erase one of the two and add its code. The first row and column are the cost of erasing everything."],
  [["cab", "bac"], ["a", "b"]], ["Keep one common letter, c, the most expensive one, and erase the other four.", "97 + 98."],
  lambda: [["a", "a"], ["ab", "a"], ["zz", "a"], ["abc", "acb"], ["delete", "leet"]] + [[word(n, "abz"), word(m, "abz")] for n, m in ((4, 5), (8, 7), (15, 12), (40, 35), (90, 80), (450, 400))],
  ["1 <= len(a), len(b) <= 1000"], "O(n * m)", "O(m)")

E("battleships-in-a-board", "ships-on-the-grid", "Count the Ships", "arrays", "matrix-walk",
  "On a grid, `X` is a part of a ship and `.` is water. Every ship is a straight line of one or more X, across or down. Between two ships there is always at least one field of water, also up, down, left and right. Return the number of ships.",
  '''
def f(board):
    ships = 0
    for r, row in enumerate(board):
        for c, field in enumerate(row):
            # Count only the first part of a ship: nothing above and nothing on the left.
            above = r > 0 and board[r - 1][c] == "X"
            left = c > 0 and row[c - 1] == "X"
            if field == "X" and not above and not left:
                ships += 1
    return ships''', '''
def f(board):
    parts = {(r, c) for r, row in enumerate(board) for c, v in enumerate(row) if v == "X"}
    ships = 0
    while parts:
        ships += 1
        stack = [parts.pop()]
        while stack:
            r, c = stack.pop()
            for p in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if p in parts:
                    parts.remove(p)
                    stack.append(p)
    return ships''',
  [((" and not above", ""), "misread"), (("r > 0 and board", "board"), "python_slip")],
  ["How do you count a long ship only once?", "Count just its first part.", "Go through all fields. An X is the first part of a ship if there is no X above it and none to its left. Count these. A flood fill works too, but needs more memory."],
  [[["X..X", "...X", "XX.."]], [["."]]], ["One single part, one ship down and one across.", "Only water."],
  lambda: [[["X"]], [["XXX"]], [["X", "X"]], [["X.X"]], [["X.", ".X"]], [["XX", "..", "XX"]]] + [(lambda g: [["".join(row) for row in g]])(fleet(n, m)) for n, m in ((4, 4), (5, 7), (8, 8), (15, 12), (100, 100))],
  ["1 <= rows, columns <= 200"], "O(rows * columns)", "O(1)")

def fleet(n, m):
    g = [["."] * m for _ in range(n)]
    for _ in range(n * m // 5):
        i, j, size, down = r(0, n - 1), r(0, m - 1), r(1, 4), r(0, 1)
        cells = [(i + k * down, j + k * (1 - down)) for k in range(size)]
        near = {(a + x, b + y) for a, b in cells for x, y in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}
        if all(a < n and b < m for a, b in cells) and all(g[a][b] == "." for a, b in near if 0 <= a < n and 0 <= b < m):
            for a, b in cells: g[a][b] = "X"
    return g
