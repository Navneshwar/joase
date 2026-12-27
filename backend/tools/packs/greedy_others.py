"""Original wording for known interview questions: greedy, bits, numbers, text and simulation."""
import random
r = random.randint
P = []
def E(id, title, topic, method, level, slug, statement, solution, second, wrong, hints, shown, whys, more, limits, time, space, **k):
    P.append(dict(id=id, title=title, topic=topic, method=method, level=level, leetcode=slug, statement=statement, solution=solution, second=second,
                  wrong=wrong, hints=hints, shown=shown, whys=whys, more=more, limits=limits, time=time, space=space, **k))
def ints(n, a, b): return [r(a, b) for _ in range(n)]
def word(n, letters="abc"): return "".join(random.choice(letters) for _ in range(n))
def pairs(n, top): return [(lambda a: [a, a + r(1, max(2, top // 4))])(r(0, top)) for _ in range(n)]
SIZES = (3, 5, 8, 12, 30)

# Greedy
E("hungry-cats", "Hungry Cats", "greedy", "sort-then-pick", "easy", "assign-cookies",
  "Cat i is happy with a fish of at least size `cats[i]`. You have fish of the sizes in `fish`, and each cat gets at most one. Return how many cats you can make happy.",
  '''
def hungry_cats(cats, fish):
    cats = sorted(cats)
    happy = 0
    for size in sorted(fish):
        # Give the smallest fish that works to the most modest cat.
        if happy < len(cats) and size >= cats[happy]:
            happy += 1
    return happy''', '''
def hungry_cats(cats, fish):
    left, happy = sorted(fish), 0
    for c in sorted(cats, reverse=True):
        if left and left[-1] >= c:
            left.pop()
            happy += 1
    return happy''',
  [(("size >= cats[happy]", "size > cats[happy]"), "off_by_one"), (("    cats = sorted(cats)\n", ""), "misread")],
  ["Which cat is the easiest to please?", "Sort both lists and start with the smallest.", "Take the fish from small to large. If the current one satisfies the most modest cat that is still hungry, that cat is done and you go to the next. Otherwise the fish is too small for everyone left."],
  [[[2, 4, 5], [2, 3]], [[1, 3], [2, 3, 4]]], ["Only the first cat accepts size 2 or 3.", ""], lambda: [[[], [1]], [[1], []], [[5], [4]], [[5], [5]]] + [[ints(n, 1, 9), ints(m, 1, 9)] for n, m in ((3, 4), (6, 5), (12, 12), (40, 30), (90, 99))] + [[ints(15000, 1, 9999), ints(15000, 1, 9999)]], ["0 <= len(cats), len(fish) <= 15000"], "O(n log n)", "O(n)")

E("one-projector", "One Projector", "greedy", "sort-then-pick", "medium", "non-overlapping-intervals",
  "A school has one projector. Each entry of `lessons` is `[start, end]`. Two lessons collide if they share more than one moment, so a lesson may start exactly when another ends. Return the smallest number of lessons you must cancel so that no two collide.",
  '''
def one_projector(lessons):
    kept = 0
    free_from = -inf
    # The lesson that ends first leaves the most room for the others.
    for start, end in sorted(lessons, key=lambda lesson: lesson[1]):
        if start >= free_from:
            kept += 1
            free_from = end
    return len(lessons) - kept''', '''
def one_projector(lessons):
    s = sorted(lessons)
    best = []
    for i, (a, b) in enumerate(s):
        best.append(1 + max((best[j] for j in range(i) if s[j][1] <= a), default=0))
    return len(s) - max(best, default=0)''',
  [(("sorted(lessons, key=lambda lesson: lesson[1])", "sorted(lessons)"), "misread"), (("if start >= free_from:", "if start > free_from:"), "off_by_one")],
  ["Cancelling as few as possible is the same as keeping as many as possible. Which lesson do you keep first?", "Keep the lesson that ends first.", "Sort by end time. Keep a lesson if it starts no earlier than the last kept one ended. The rest are cancelled."],
  [[[[1, 4], [4, 6], [2, 3], [6, 9]]], [[[1, 2], [1, 2]]]], ["Cancel [1, 4].", ""], lambda: [[[]], [[[1, 5]]], [[[1, 9], [2, 3], [4, 5]]]] + [[pairs(n, 3 * n)] for n in (4, 7, 12, 30, 90)] + [[[[1, 2], [2, 4], [1, 4]]], [pairs(9000, 10**6)]], ["0 <= len(lessons) <= 9000", "start < end"], "O(n log n)", "O(n)")

E("balloon-arrows", "Arrow Through Balloons", "greedy", "sort-then-pick", "medium", "minimum-number-of-arrows-to-burst-balloons",
  "Balloons float in front of a wall. Balloon i covers the wall from `balloons[i][0]` to `balloons[i][1]`, both ends included. An arrow shot straight up at position x bursts every balloon that covers x. Return the smallest number of arrows that bursts all balloons.",
  '''
def balloon_arrows(balloons):
    arrows = 0
    last_arrow = -inf
    for left, right in sorted(balloons, key=lambda balloon: balloon[1]):
        if left > last_arrow:
            # Shoot at the far right end to hit as many later ones as possible.
            arrows += 1
            last_arrow = right
    return arrows''', '''
def balloon_arrows(balloons):
    left, count = [tuple(b) for b in balloons], 0
    while left:
        x = min(b for _, b in left)
        left = [b for b in left if not b[0] <= x <= b[1]]
        count += 1
    return count''',
  [(("if left > last_arrow:", "if left >= last_arrow:"), "off_by_one"), (("key=lambda balloon: balloon[1]", "key=lambda balloon: balloon[0]"), "misread")],
  ["The balloon that ends first must be hit by some arrow. Where would you aim?", "Aim at the right end of the balloon that ends first.", "Sort by right end. If the last arrow already hit the balloon, go on. If not, shoot a new arrow at its right end."],
  [[[[3, 9], [1, 4], [11, 15], [8, 12]]], [[[1, 2], [2, 3]]]], ["Shoot at 4 and at 12.", "Both contain 2."], lambda: [[[]], [[[1, 1]]], [[[1, 2], [3, 4]]], [[[1, 9], [2, 3], [5, 6]]]] + [[pairs(n, 3 * n)] for n in (4, 7, 12, 30, 90)] + [[pairs(9000, 10**6)]], ["0 <= len(balloons) <= 9000"], "O(n log n)", "O(n)")

E("joker-brackets", "Joker Brackets", "greedy", "farthest-reach", "medium", "valid-parenthesis-string",
  "A text holds `(`, `)` and `*`. Each star is a joker: it can stand for `(`, for `)` or for nothing. Return True if the stars can be chosen so that every bracket has its partner in the right order.",
  '''
def joker_brackets(text):
    # The number of open brackets can be anything from low to high.
    low = high = 0
    for c in text:
        low += 1 if c == "(" else -1
        high += -1 if c == ")" else 1
        if high < 0:
            return False
        low = max(low, 0)
    return low == 0''', '''
def joker_brackets(text):
    states = {0}
    for c in text:
        step = {"(": [1], ")": [-1], "*": [1, 0, -1]}[c]
        states = {s + d for s in states for d in step if s + d >= 0}
    return 0 in states''',
  [(("        low = max(low, 0)\n", ""), "misread"), ('''
def joker_brackets(text):
    return abs(text.count("(") - text.count(")")) <= text.count("*")''', "misread")],
  ["After reading \"(*\", how many brackets can be open?", "Do not decide on the stars. Keep the range of possible counts.", "Track the smallest and largest number of open brackets. A star widens the range by one on both sides. The smallest never goes below 0. If the largest does, it fails. At the end 0 must be possible."],
  [["(*))"], ["*("]], ["The star is an opening bracket.", "Nothing closes the last bracket."], lambda: [[""], ["*"], ["("], [")*"], ["()"], ["(*)"], ["((*)"]] + [[word(n, "()*")] for n in (5, 6, 8, 12, 40)] + [["(" * 5000 + "*" * 5000 + ")" * 6000]], ["0 <= len(text) <= 20000"], "O(n)", "O(1)")

E("two-offices", "Two Offices", "greedy", "sort-then-pick", "medium", "two-city-scheduling",
  "A company sends an even number of people to interviews, half to office A and half to office B. `fares[i]` is `[cost to A, cost to B]` for person i. Return the smallest total cost.",
  '''
def two_offices(fares):
    # Those who save the most by going to A come first.
    fares = sorted(fares, key=lambda fare: fare[0] - fare[1])
    half = len(fares) // 2
    return sum(a for a, _ in fares[:half]) + sum(b for _, b in fares[half:])''', '''
def two_offices(fares):
    best = {0: 0}
    for a, b in fares:
        new = {}
        for k, c in best.items():
            new[k + 1] = min(new.get(k + 1, inf), c + a)
            new[k] = min(new.get(k, inf), c + b)
        best = new
    return best[len(fares) // 2]''',
  [(("key=lambda fare: fare[0] - fare[1]", "key=lambda fare: fare[0]"), "misread"), ('''
def two_offices(fares):
    return sum(min(f) for f in fares)''', "misread")],
  ["Send everyone to B first. Whom would you then move to A?", "What counts is the difference between the two fares.", "Sort by cost to A minus cost to B. The first half goes to A, because they save the most there or lose the least. The others go to B."],
  [[[[20, 50], [40, 10], [60, 30], [15, 45]]], [[[1, 9], [1, 2]]]], ["The first and the last go to A: 20 + 10 + 30 + 15.", ""], lambda: [[[[5, 5], [5, 5]]], [[[9, 1], [8, 1]]]] + [[[ints(2, 1, 99) for _ in range(2 * n)]] for n in (2, 3, 4, 6, 10, 30, 45)] + [[[ints(2, 1, 1000) for _ in range(14000)]]], ["2 <= len(fares) <= 14000, even"], "O(n log n)", "O(n)")

E("moving-van", "Moving Van", "greedy", "sort-then-pick", "easy", "maximum-units-on-a-truck",
  "A van has room for `room` boxes. `kinds[i]` is `[number of boxes, books per box]` for one kind of box. You may load any number of boxes of each kind. Return the largest number of books you can take.",
  '''
def moving_van(kinds, room):
    books = 0
    for boxes, each in sorted(kinds, key=lambda kind: -kind[1]):
        take = min(boxes, room)
        books += take * each
        room -= take
    return books''', '''
def moving_van(kinds, room):
    every = sorted((e for b, e in kinds for _ in range(b)), reverse=True)
    return sum(every[:room])''',
  [(("key=lambda kind: -kind[1]", "key=lambda kind: -kind[0] * kind[1]"), "misread"), (("take = min(boxes, room)", "take = boxes if boxes <= room else 0"), "misread")],
  ["Every box takes the same room. Which one do you load first?", "Always take the box with the most books.", "Sort the kinds by books per box, largest first. Load as many of each as there are and as fit."],
  [[[[2, 5], [4, 3], [1, 6]], 4], [[[5, 10]], 3]], ["6 + 5 + 5 + 3.", ""], lambda: [[[[1, 1]], 0], [[[2, 5], [2, 5]], 10], [[[1, 4]], 1]] + [[[ints(2, 1, 12) for _ in range(n)], r(1, 6 * n)] for n in (2, 4, 7, 15, 40, 80)] + [[[ints(2, 1, 500) for _ in range(9000)], 900000]], ["1 <= len(kinds) <= 9000", "0 <= room"], "O(n log n)", "O(n)")

E("rose-beds", "Room for Roses", "greedy", "sort-then-pick", "easy", "can-place-flowers",
  "Pots stand in a row. In `pots`, 1 is a pot with a rose and 0 an empty one. Roses need space: no two roses may stand in neighbouring pots, and that is true now. Return True if you can plant `more` further roses.",
  '''
def room_for_roses(pots, more):
    pots = [0] + pots + [0]
    for i in range(1, len(pots) - 1):
        if pots[i - 1] == pots[i] == pots[i + 1] == 0:
            pots[i] = 1
            more -= 1
    return more <= 0''', '''
def room_for_roses(pots, more):
    gaps = "".join(map(str, [1, 0] + pots + [0, 1])).split("1")
    return sum(max(0, (len(g) - 1) // 2) for g in gaps) >= more''',
  [(("            pots[i] = 1\n", ""), "misread"), (("pots = [0] + pots + [0]", "pots = pots[:]"), "missed_empty")],
  ["Can a rose stand in the very first pot?", "Plant in the first pot that is possible. Waiting never helps.", "Go from left to right. If a pot and both its neighbours are empty, plant there. Outside the row counts as empty. Compare the number planted with the number wanted."],
  [[[0, 0, 1, 0, 0], 2], [[0, 1, 0, 0, 0], 2]], ["", ""], lambda: [[[0], 1], [[1], 1], [[1], 0], [[0, 0], 1], [[0, 0], 2], [[0, 0, 0], 2], [[0, 0, 1, 0, 0], 2], [[0, 1, 0], 1], [[1, 0, 0, 0, 0, 0, 1], 2], [[0] * 15000, 7501], [[0] * 15001, 7501]], ["1 <= len(pots) <= 20000", "0 <= more"], "O(n)", "O(n)")

E("up-and-down-road", "Up and Down Road", "greedy", "farthest-reach", "medium", "wiggle-subsequence",
  "You want the longest zigzag from a list of `heights`: go up, then down, then up and so on, or start with down. You may leave out heights, but keep the order. Equal heights next to each other do not count as up or down. Return the length of the longest zigzag. One height alone has length 1.",
  '''
def up_and_down_road(heights):
    up = down = 1
    for before, now in zip(heights, heights[1:]):
        if now > before:
            # A step up can follow the best road that ended going down.
            up = down + 1
        elif now < before:
            down = up + 1
    return max(up, down)''', '''
def up_and_down_road(heights):
    n = len(heights)
    up, down = [1] * n, [1] * n
    for i in range(n):
        for j in range(i):
            if heights[i] > heights[j]:
                up[i] = max(up[i], down[j] + 1)
            elif heights[i] < heights[j]:
                down[i] = max(down[i], up[j] + 1)
    return max(up + down)''',
  [(("up = down + 1", "up += 1"), "misread"), (("elif now < before:", "else:"), "off_by_one")],
  ["In 1, 5, 7, 9, 2, how many of the climbing heights do you need?", "Only the turning points matter.", "Keep two lengths: the best zigzag that ends with a step up, and one that ends with a step down. A rise extends the one that ended down, a fall extends the one that ended up."],
  [[[3, 8, 5, 6, 1, 4]], [[1, 2, 3, 4]]], ["Every step changes direction.", "Only one step counts."], lambda: [[[5]], [[5, 5]], [[5, 5, 6]], [[3, 1]], [[1, 1, 2, 2, 1, 1]]] + [[ints(n, 0, 9)] for n in (5, 9, 20, 60, 120)] + [[ints(18000, 0, 999)]], ["1 <= len(heights) <= 18000"], "O(n)", "O(1)")

E("biggest-house-number", "Biggest House Number", "greedy", "sort-then-pick", "medium", "largest-number",
  "You have number plates in `plates` and hang them side by side in any order, all of them. Return the largest number you can form, as text. If the result is only zeros, return `\"0\"`.",
  '''
def biggest_house_number(plates):
    def compare(a, b):
        # Try both orders of two plates and take the better one.
        return -1 if a + b > b + a else 1 if a + b < b + a else 0

    texts = sorted(map(str, plates), key=cmp_to_key(compare))
    return "0" if texts[0] == "0" else "".join(texts)''', '''
def biggest_house_number(plates):
    if len(plates) <= 7:
        return str(max(int("".join(map(str, p))) for p in permutations(plates)))
    texts = sorted(map(str, plates), key=lambda t: (t * 12)[:12], reverse=True)
    return str(int("".join(texts)))''',
  [(("sorted(map(str, plates), key=cmp_to_key(compare))", "sorted(map(str, plates), reverse=True)"), "misread"), (('"0" if texts[0] == "0" else ', ""), "missed_empty")],
  ["Which comes first, 3 or 30?", "Compare two plates by trying both orders.", "Put a before b if the text a + b is larger than b + a. Sort all plates with this rule and join them. If the first one is 0, all are."],
  [[[10, 2]], [[7, 72, 70, 4]]], ["210 is more than 102.", ""], lambda: [[[0, 0]], [[1]], [[0]], [[12, 121]], [[8308, 830]], [[432, 43243]]] + [[ints(n, 0, 120)] for n in (4, 5, 6, 7)] + [[ints(500, 0, 9999)]], ["1 <= len(plates) <= 500", "0 <= plates[i] <= 100000"], "O(n log n)", "O(n)")

E("mix-the-paint", "Mix the Paint", "greedy", "farthest-reach", "medium", "merge-triplets-to-form-target-triplet",
  "A paint is written as `[red, yellow, blue]`. When you mix two paints, you get the larger red, the larger yellow and the larger blue of both. You may mix as often as you like, starting from the `paints` you own. Return True if you can get exactly the paint `wanted`.",
  '''
def mix_the_paint(paints, wanted):
    reached = [False] * 3
    for paint in paints:
        # A paint with too much of any colour would spoil the mix.
        if all(have <= want for have, want in zip(paint, wanted)):
            for i in range(3):
                reached[i] = reached[i] or paint[i] == wanted[i]
    return all(reached)''', '''
def mix_the_paint(paints, wanted):
    seen = {tuple(p) for p in paints}
    todo = list(seen)
    while todo:
        a = todo.pop()
        for p in paints:
            b = tuple(map(max, a, p))
            if b not in seen:
                seen.add(b)
                todo.append(b)
    return tuple(wanted) in seen''',
  [('''
def mix_the_paint(paints, wanted):
    return all(any(p[i] == wanted[i] for p in paints) for i in range(3))''', "misread")],
  ["Which paints can never be part of the mix?", "Sort out the paints that have too much of something.", "Ignore every paint with a value above the wanted one. Mix all the others: this cannot go too far. Check whether each of the three values is reached."],
  [[[[4, 1, 2], [2, 6, 3], [4, 3, 7]], [4, 6, 3]], [[[5, 6, 2], [3, 4, 8]], [3, 1, 8]]], ["Mix the first two.", "No paint has so little yellow."], lambda: [[[[1, 1, 1]], [1, 1, 1]], [[[1, 2, 3]], [3, 2, 1]], [[[5, 1, 1], [1, 5, 9], [1, 1, 5]], [5, 5, 5]], [[[5, 1, 1], [1, 5, 1], [1, 1, 5]], [5, 5, 5]]] + [[[ints(3, 1, 5) for _ in range(n)], ints(3, 2, 5)] for n in (3, 5, 6, 8, 10, 12, 14)] + [[[ints(3, 1, 900) for _ in range(15000)], [850, 860, 870]]], ["1 <= len(paints) <= 15000"], "O(n)", "O(1)")

E("coins-for-stars", "Coins for Stars", "greedy", "sort-then-pick", "medium", "bag-of-tokens",
  "In a game each token has a value. You start with `energy` and 0 stars. Each token can be used once, in one of two ways:\n\n- Pay its value in energy and get 1 star. You need enough energy.\n- Give back 1 star and get its value as energy.\n\nReturn the largest number of stars you can hold at any moment.",
  '''
def coins_for_stars(tokens, energy):
    tokens = sorted(tokens)
    left, right = 0, len(tokens) - 1
    stars = best = 0
    while left <= right:
        if energy >= tokens[left]:
            # Buy stars where they are cheap.
            energy -= tokens[left]
            left += 1
            stars += 1
            best = max(best, stars)
        elif stars > 0:
            # Sell a star where it brings the most.
            energy += tokens[right]
            right -= 1
            stars -= 1
        else:
            break
    return best''', '''
def coins_for_stars(tokens, energy):
    seen, best = set(), 0
    todo = [(0, energy, 0)]
    while todo:
        used, e, s = todo.pop()
        if (used, s) in seen:
            continue
        seen.add((used, s))
        best = max(best, s)
        for i, t in enumerate(tokens):
            if not used >> i & 1:
                if e >= t:
                    todo.append((used | 1 << i, e - t, s + 1))
                if s:
                    todo.append((used | 1 << i, e + t, s - 1))
    return best''',
  [(("return best", "return stars"), "wrong_return"), (("    tokens = sorted(tokens)\n", ""), "misread")],
  ["Which token do you pay for, and which one do you sell a star for?", "Buy the cheapest, sell for the dearest.", "Sort the tokens. While you can pay the cheapest one left, do so. When you cannot, give back a star for the dearest one. Remember the best number of stars, because the last sale may not pay off."],
  [[[150, 250, 300, 450], 300], [[100], 50]], ["Buy 150, sell for 450, buy 250 and 300.", ""], lambda: [[[], 5], [[5], 5], [[1, 1, 1], 2], [[71, 55, 82], 54]] + [[ints(n, 1, 60), r(5, 70)] for n in (3, 4, 5, 6, 7, 8)] + [[ints(15000, 1, 9000), 5000]], ["0 <= len(tokens) <= 15000", "0 <= tokens[i]", "0 <= energy"], "O(n log n)", "O(n)")

E("no-equal-crowds", "No Equal Crowds", "greedy", "sort-then-pick", "medium", "minimum-deletions-to-make-character-frequencies-unique",
  "Take letters out of `text` until no two different letters appear the same number of times. A letter that is completely gone does not count. Return the smallest number of letters you must take out.",
  '''
def no_equal_crowds(text):
    removed = 0
    allowed = inf
    for count in sorted(Counter(text).values(), reverse=True):
        # The next letter must appear less often than the one before it.
        keep = max(0, min(count, allowed))
        removed += count - keep
        allowed = keep - 1
    return removed''', '''
def no_equal_crowds(text):
    used, removed = set(), 0
    for count in Counter(text).values():
        while count and count in used:
            count -= 1
            removed += 1
        used.add(count)
    return removed''',
  [(("max(0, min(count, allowed))", "min(count, allowed)"), "missed_empty"), (("allowed = keep - 1", "allowed = count - 1"), "misread")],
  ["Three letters appear 3, 3 and 2 times. What do you do?", "Only the counts matter. Handle the largest first.", "Sort the counts from large to small. Each may be at most one less than the count kept before it, but never below 0. Add up what has to go."],
  [['xxyyzz'], ["aab"]], ["Make the counts 2, 1 and 0.", "2 and 1 already differ."], lambda: [[""], ["a"], ["ab"], ["abc"], ["ceabaacb"]] + [[word(n, l)] for n, l in ((9, "abcd"), (20, "abcdef"), (60, "abcdefgh"), (150, "abcdefghijkl"), (20000, "abcdefghijklmnopqrstuvwxyz"))], ["0 <= len(text) <= 20000"], "O(n)", "O(alphabet)")

E("fewest-shelves-of-letters", "Fewest Pieces", "greedy", "farthest-reach", "medium", "optimal-partition-of-string",
  "Cut a ribbon of letters `ribbon` into pieces so that no piece holds the same letter twice. Every letter belongs to exactly one piece. Return the smallest possible number of pieces.",
  '''
def fewest_pieces(ribbon):
    pieces = 1
    seen = set()
    for letter in ribbon:
        if letter in seen:
            # Cut as late as possible, just before the repeat.
            pieces += 1
            seen = set()
        seen.add(letter)
    return pieces''', '''
def fewest_pieces(ribbon):
    best = [0]
    for i in range(1, len(ribbon) + 1):
        low, j, seen = inf, i - 1, set()
        while j >= 0 and ribbon[j] not in seen:
            seen.add(ribbon[j])
            low = min(low, best[j] + 1)
            j -= 1
        best.append(low)
    return best[-1]''',
  [(("pieces = 1", "pieces = 0"), "wrong_start"), (("            seen = set()\n", ""), "misread")],
  ["Is it ever good to cut earlier than you must?", "Make every piece as long as possible.", "Collect the letters of the current piece in a set. When a letter is already in it, cut there and start a new set with this letter."],
  [['balloon'], ["ssss"]], ["bal, lo, on.", ""], lambda: [["a"], ["ab"], ["aa"], ["abcabc"]] + [[word(n, l)] for n, l in ((6, "abc"), (12, "abcd"), (30, "abcdef"), (90, "abcdefgh"), (300, "ab"), (20000, "abcdefghijklmnopqrstuvwxyz"))], ["1 <= len(ribbon) <= 20000"], "O(n)", "O(alphabet)")

# Others
E("lamps-switched-on", "Lamps Switched On", "others", "bit-tricks", "easy", "number-of-1-bits",
  "A control panel stores its lamps as one whole number `panel`: each 1 in its binary form is a lamp that is on. Return how many lamps are on.",
  '''
def lamps_switched_on(panel):
    count = 0
    while panel:
        # This removes exactly the lowest 1.
        panel &= panel - 1
        count += 1
    return count''', '''
def lamps_switched_on(panel):
    return bin(panel).count("1")''',
  [('''
def lamps_switched_on(panel):
    count = 0
    while panel > 1:
        count += panel % 2
        panel //= 2
    return count''', "wrong_loop")],
  ["What is 13 in binary?", "Look at the last binary digit, then drop it.", "`panel % 2` is the last binary digit and `panel // 2` removes it. Faster: `panel & (panel - 1)` clears the lowest 1, so you loop once per lamp."],
  [[13], [0]], ["13 is 1101.", ""], lambda: [[n] for n in (1, 2, 3, 7, 8, 128, 255, 1023, 4294967293, 2147483648)], ["0 <= panel < 2³²"], "O(number of ones)", "O(1)")

E("mirror-the-panel", "Mirror the Panel", "others", "bit-tricks", "easy", "reverse-bits",
  "A number `panel` is written with exactly 32 binary digits, zeros in front included. Read these 32 digits from right to left and return the number you get.",
  '''
def mirror_the_panel(panel):
    mirrored = 0
    for _ in range(32):
        # Push the last digit of panel to the end of mirrored.
        mirrored = mirrored * 2 + panel % 2
        panel //= 2
    return mirrored''', '''
def mirror_the_panel(panel):
    return int(format(panel, "032b")[::-1], 2)''',
  [(("for _ in range(32):", "while panel:"), "wrong_loop"), (("range(32)", "range(31)"), "off_by_one")],
  ["What happens to the zeros in front?", "Take digits from the right end of one number and add them to the right end of another.", "Repeat 32 times: double the result, add the last binary digit of the input, and halve the input."],
  [[1], [1234]], ["The single 1 moves to the front: 2³¹.", ""], lambda: [[n] for n in (0, 2, 3, 4294967295, 4294967293, 2147483648, 65536, 12345678, 255, 1431655765)], ["0 <= panel < 2³²"], "O(1)", "O(1)")

E("three-copies-and-one", "Three Copies and One", "others", "bit-tricks", "medium", "single-number-ii",
  "Every number in `stamps` appears exactly three times, except one that appears once. Numbers can be negative. Return the single one. Try it without a dictionary.",
  '''
def three_copies_and_one(stamps):
    ones = twos = 0
    for stamp in stamps:
        # A binary digit goes ones -> twos -> gone after three copies.
        ones = (ones ^ stamp) & ~twos
        twos = (twos ^ stamp) & ~ones
    return ones''', '''
def three_copies_and_one(stamps):
    return next(s for s in stamps if stamps.count(s) == 1)''',
  [('''
def three_copies_and_one(stamps):
    result = 0
    for stamp in stamps:
        result ^= stamp
    return result''', "misread")],
  ["Write the numbers in binary below each other. What do the column sums tell you?", "Count each binary digit modulo 3.", "Digits from numbers that come three times add up to a multiple of 3 in every column. What is left belongs to the single number. Two helper numbers can keep these counts for all columns at once."],
  [[[5, 8, 5, 5]], [[4, 7, 4, 7, 4, 7, 30]]], ["", ""], lambda: [[[7]], [[-1, -1, 5, -1]], [[4, 4, 4, -9]]] + [(lambda a: [random.sample(a[1:] * 3 + a[:1], 3 * n - 2)])(random.sample(range(-5 * n, 5 * n), n)) for n in (2, 3, 5, 9, 20, 60)] + [[[x for x in range(1, 5000) for _ in range(3)] + [0]]], ["1 <= len(stamps) <= 20000"], "O(n)", "O(1)")

E("two-odd-socks", "Two Odd Socks", "others", "bit-tricks", "medium", "single-number-iii",
  "In a drawer every sock number in `socks` appears exactly twice, except two different numbers that appear once. Return these two, the smaller one first.",
  '''
def two_odd_socks(socks):
    both = 0
    for sock in socks:
        both ^= sock
    # The lowest 1 in both is a digit where the two numbers differ.
    split = both & -both
    first = 0
    for sock in socks:
        if sock & split:
            first ^= sock
    return sorted([first, both ^ first])''', '''
def two_odd_socks(socks):
    return sorted(s for s, n in Counter(socks).items() if n == 1)''',
  [(("return sorted([first, both ^ first])", "return [first, both ^ first]"), "wrong_order"), (("split = both & -both", "split = 1"), "misread")],
  ["What is left when you combine all numbers with xor?", "It is the xor of the two odd ones. A 1 in it is a place where they differ.", "Pick any binary digit where the two differ and split the socks into two heaps by it. Pairs stay together, and each heap holds one odd sock. The xor of a heap gives its odd sock."],
  [[[4, 9, 4, 6, 9, 8]], [[0, 1]]], ["", ""], lambda: [[[7, 3]], [[4, 6]], [[8, 2, 2, 12]]] + [(lambda a: [random.sample(a[2:] * 2 + a[:2], 2 * n - 2)])(random.sample(range(9 * n), n)) for n in (3, 4, 6, 12, 40, 90)] + [[[x for x in range(8000) for _ in range(2)] + [9001, 9500]]], ["2 <= len(socks) <= 20000", "0 <= socks[i]"], "O(n)", "O(1)")

E("different-switches", "Different Switches", "others", "bit-tricks", "easy", "hamming-distance",
  "Two machines store their switches as whole numbers `a` and `b`. Compare their binary forms digit by digit, with zeros added in front of the shorter one. Return at how many places they differ.",
  '''
def different_switches(a, b):
    # Xor has a 1 exactly where the digits differ.
    different = a ^ b
    count = 0
    while different:
        count += different & 1
        different >>= 1
    return count''', '''
def different_switches(a, b):
    return sum(x != y for x, y in zip(format(a, "040b"), format(b, "040b")))''',
  [(("different = a ^ b", "different = abs(a - b)"), "misread"), (("different = a ^ b", "different = a | b"), "misread")],
  ["Which operation gives 1 for different digits and 0 for equal ones?", "Combine both numbers with xor.", "The xor of the numbers has a 1 at every place where they differ. Count these ones."],
  [[1, 4], [3, 1]], ["001 and 100 differ at two places.", ""], lambda: [[0, 0], [7, 7], [0, 255], [8, 7], [1023, 0], [93, 73], [2147483647, 0], [123456, 654321], [6, 9]], ["0 <= a, b < 2³¹"], "O(number of digits)", "O(1)")

E("shared-by-the-range", "Shared by the Range", "others", "bit-tricks", "medium", "bitwise-and-of-numbers-range",
  "Combine all whole numbers from `low` to `high`, both included, with the bitwise and (`&`). Return the result. The range can be very long, so do not go through it.",
  '''
def shared_by_the_range(low, high):
    dropped = 0
    # Digits at the end change inside the range, so they become 0.
    while low != high:
        low >>= 1
        high >>= 1
        dropped += 1
    return low << dropped''', '''
def shared_by_the_range(low, high):
    while high > low:
        high &= high - 1
    return high''',
  [(("return low << dropped", "return low"), "wrong_return"), ('''
def shared_by_the_range(low, high):
    return low & high''', "misread")],
  ["When you count from 5 to 7, which binary digits change at least once?", "Only the digits at the front that both ends share survive.", "Drop the last digit of both numbers until they are equal. That is the shared front part. Put as many zeros behind it as you dropped digits."],
  [[5, 7], [3, 1000000]], ["101 & 110 & 111 = 100.", ""], lambda: [[0, 0], [9, 9], [0, 1], [6, 7], [12, 15], [10, 20], [1000, 1023], [1024, 1100], [2147483646, 2147483647], [26, 30]], ["0 <= low <= high < 2³¹"], "O(number of digits)", "O(1)")

E("prime-lockers", "Prime Lockers", "others", "number-theory", "medium", "count-primes",
  "Lockers are numbered from 1. A locker is special if its number is prime: larger than 1 and divisible only by 1 and itself. Return how many special lockers have a number smaller than `n`.",
  '''
def prime_lockers(n):
    if n < 3:
        return 0
    prime = [True] * n
    prime[0] = prime[1] = False
    for number in range(2, int(n ** 0.5) + 1):
        if prime[number]:
            # Smaller multiples were crossed out by smaller primes.
            for multiple in range(number * number, n, number):
                prime[multiple] = False
    return sum(prime)''', '''
def prime_lockers(n):
    return sum(all(k % d for d in range(2, int(k ** .5) + 1)) for k in range(2, n))''',
  [(("range(number * number, n, number)", "range(number, n, number)"), "misread"), (("prime = [True] * n", "prime = [True] * (n + 1)"), "off_by_one"), (("    if n < 3:\n        return 0\n", ""), "missed_empty")],
  ["If 2 is prime, which numbers can you cross out at once?", "Cross out multiples instead of testing each number.", "Make a list of yes for all numbers below n. For each number that is still yes, starting with 2, set its multiples to no, beginning with its square. Count what remains. This is the sieve of Eratosthenes."],
  [[10], [2]], ["2, 3, 5 and 7.", ""], lambda: [[n] for n in (0, 1, 3, 4, 5, 6, 12, 30, 100, 101, 1500, 400000)], ["0 <= n <= 400000"], "O(n log log n)", "O(n)")

E("repeating-wallpaper", "Repeating Wallpaper", "others", "number-theory", "easy", "greatest-common-divisor-of-strings",
  "A pattern fits a strip of wallpaper if the strip is that pattern written one or more times in a row. Given two strips `first` and `second`, return the longest pattern that fits both, or an empty text if there is none.",
  '''
def repeating_wallpaper(first, second):
    # With a shared pattern, the order of the two strips makes no difference.
    if first + second != second + first:
        return ""
    return first[:gcd(len(first), len(second))]''', '''
def repeating_wallpaper(first, second):
    for size in range(min(len(first), len(second)), 0, -1):
        p = first[:size]
        if len(first) % size == 0 == len(second) % size and p * (len(first) // size) == first and p * (len(second) // size) == second:
            return p
    return ""''',
  [(('    if first + second != second + first:\n        return ""\n', ""), "misread"), (("gcd(len(first), len(second))", "min(len(first), len(second))"), "misread")],
  ["Which lengths can the pattern have at all?", "Its length divides both lengths.", "If a shared pattern exists, joining the strips in either order gives the same text. Then the pattern's length is the greatest common divisor of both lengths."],
  [['XYXYXY', 'XYXY'], ['MOON', 'STAR']], ["", ""], lambda: [["A", "A"], ["A", "B"], ["AB", "ABA"], ["AAAA", "AA"]] + [[p * a, p * b] for p, a, b in (("AB", 6, 4), ("ABA", 2, 3), ("XYZX", 9, 6), ("AAB", 4000, 2500))] + [["AB" * 5 + "A", "AB" * 5], ["ABAB", "AB" * 3 + "BA"]], ["1 <= len(first), len(second) <= 20000"], "O(n + m)", "O(n + m)")

E("same-both-ways", "Same Both Ways", "others", "simulation", "easy", "palindrome-number",
  "Return True if the whole number `n` reads the same from left to right and from right to left. A negative number never does, because of its minus sign. Try it without turning the number into text.",
  '''
def same_both_ways(n):
    if n < 0:
        return False
    rest, turned = n, 0
    while rest:
        turned = turned * 10 + rest % 10
        rest //= 10
    return turned == n''', '''
def same_both_ways(n):
    return str(n) == str(n)[::-1]''',
  [(("    if n < 0:\n        return False\n", "    n = abs(n)\n"), "misread"), (("return turned == n", "return turned == rest"), "wrong_return")],
  ["How do you get the last digit of a number?", "Build the number backwards and compare.", "`n % 10` is the last digit and `n // 10` removes it. Append each digit to a new number by multiplying that by 10. At the end compare it with the original."],
  [[121], [-121]], ["", "Backwards it would be 121-."], lambda: [[n] for n in (0, 7, 10, 11, 100, 1001, 1221, 12321, 123421, 2147447412, 2147483647)], ["-2³¹ <= n < 2³¹"], "O(number of digits)", "O(1)")

E("number-in-the-mirror", "Number in the Mirror", "others", "simulation", "medium", "reverse-integer",
  "Turn the digits of the whole number `n` round. The sign stays in front, and zeros that end up at the front disappear. If the result is smaller than -2³¹ or larger than 2³¹ - 1, return 0.",
  '''
def number_in_the_mirror(n):
    sign = -1 if n < 0 else 1
    rest, turned = abs(n), 0
    while rest:
        turned = turned * 10 + rest % 10
        rest //= 10
    turned *= sign
    return turned if -2 ** 31 <= turned < 2 ** 31 else 0''', '''
def number_in_the_mirror(n):
    m = int(str(abs(n))[::-1]) * (1 if n >= 0 else -1)
    return m if -2147483648 <= m <= 2147483647 else 0''',
  [(("return turned if -2 ** 31 <= turned < 2 ** 31 else 0", "return turned"), "misread"), (("rest, turned = abs(n), 0", "rest, turned = n, 0"), "wrong_loop")],
  ["What are -7 // 10 and -7 % 10 in Python?", "Set the sign aside and work with a positive number.", "Take digits from the end and append them to the result. Put the sign back at the end and check the limits."],
  [[123], [-120]], ["", "-021 is -21."], lambda: [[n] for n in (0, 5, -8, 100, 1534236469, -2147483648, 2147483647, 1463847412, -1463847412, 7463847412 % 2**31, 900000)], ["-2³¹ <= n < 2³¹"], "O(number of digits)", "O(1)")

E("add-in-binary", "Add in Binary", "others", "simulation", "easy", "add-binary",
  "Two binary numbers are given as texts `a` and `b` of 0s and 1s. Return their sum as a binary text. Add digit by digit, as on paper, instead of converting the whole numbers.",
  '''
def add_in_binary(a, b):
    i, j = len(a) - 1, len(b) - 1
    carry = 0
    digits = []
    while i >= 0 or j >= 0 or carry:
        total = carry
        if i >= 0:
            total += int(a[i])
        if j >= 0:
            total += int(b[j])
        digits.append(str(total % 2))
        carry = total // 2
        i -= 1
        j -= 1
    return "".join(reversed(digits))''', '''
def add_in_binary(a, b):
    return bin(int(a, 2) + int(b, 2))[2:]''',
  [(("while i >= 0 or j >= 0 or carry:", "while i >= 0 or j >= 0:"), "wrong_loop"), (('"".join(reversed(digits))', '"".join(digits)'), "wrong_order")],
  ["What is 1 + 1 in binary, and what do you carry?", "Add from the right with a carry.", "Go through both texts from the end. Add the two digits and the carry. Write the remainder by 2 and carry the rest. Continue while there are digits or a carry. Turn the result round."],
  [["11", "1"], ['1101', '111']], ["", ""], lambda: [["0", "0"], ["1", "1"], ["1111", "1"], ["1", "111"], ["100", "110010"]] + [["1" + word(n, "01"), "1" + word(m, "01")] for n, m in ((5, 3), (9, 12), (30, 30), (90, 40), (9000, 9000))], ["1 <= len(a), len(b) <= 10000", "No zeros in front, except for 0 itself"], "O(n + m)", "O(n + m)")

E("cinema-row-names", "Cinema Row Names", "others", "number-theory", "easy", "excel-sheet-column-title",
  "A huge cinema names its rows A, B, ... Z, then AA, AB, ... AZ, BA and so on. Return the name of row number `row`, counted from 1.",
  '''
def cinema_row_names(row):
    name = ""
    while row:
        # The letters stand for 1 to 26 and there is no zero.
        row -= 1
        name = chr(ord("A") + row % 26) + name
        row //= 26
    return name''', '''
def cinema_row_names(row):
    size, count = 1, 26
    while row > count:
        row -= count
        size, count = size + 1, count * 26
    row -= 1
    out = ""
    for _ in range(size):
        out = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[row % 26] + out
        row //= 26
    return out''',
  [(("        # The letters stand for 1 to 26 and there is no zero.\n        row -= 1\n", ""), "off_by_one")],
  ["What are the names of rows 26, 27 and 52?", "It is almost a number in base 26, but without a zero.", "Subtract 1 first. Then the remainder by 26 is the last letter, counted from A = 0. Divide by 26 and repeat for the letters before it."],
  [[28], [701]], ["", ""], lambda: [[n] for n in (1, 2, 26, 27, 52, 53, 676, 702, 703, 18278, 18279, 2147483647)], ["1 <= row < 2³¹"], "O(log n)", "O(1)")

E("cinema-row-numbers", "Cinema Row Numbers", "others", "number-theory", "easy", "excel-sheet-column-number",
  "A huge cinema names its rows A, B, ... Z, then AA, AB, ... AZ, BA and so on. Given the `name` of a row, return its number, counted from 1.",
  '''
def cinema_row_numbers(name):
    number = 0
    for letter in name:
        # Moving one place to the left makes a letter worth 26 times more.
        number = number * 26 + ord(letter) - ord("A") + 1
    return number''', '''
def cinema_row_numbers(name):
    return sum(("ABCDEFGHIJKLMNOPQRSTUVWXYZ".index(c) + 1) * 26 ** i for i, c in enumerate(reversed(name)))''',
  [((' - ord("A") + 1', ' - ord("A")'), "off_by_one"), (("number * 26", "number * 10"), "misread")],
  ["What is the row after Z? And after AZ?", "Read it like a number with 26 different digits, worth 1 to 26.", "Go from left to right. Multiply what you have by 26 and add the value of the next letter, with A = 1."],
  [['AF'], ['CD']], ["26 + 6.", "3 × 26 + 4."], lambda: [[n] for n in ("A", "Z", "AA", "AZ", "BA", "ZZ", "AAA", "ABC", "FXSHRXW", "QQ")], ["1 <= len(name) <= 7"], "O(length)", "O(1)")

E("clap-and-stomp", "Clap and Stomp", "others", "simulation", "easy", "fizz-buzz",
  "Children count from 1 to `n`. For a multiple of 3 they say `Clap`, for a multiple of 5 `Stomp`, and for a multiple of both `ClapStomp`. For all others they say the number. Return everything they say as a list of texts.",
  '''
def clap_and_stomp(n):
    said = []
    for number in range(1, n + 1):
        word = "Clap" * (number % 3 == 0) + "Stomp" * (number % 5 == 0)
        said.append(word or str(number))
    return said''', '''
def clap_and_stomp(n):
    out = [str(i) for i in range(n + 1)]
    out[::3] = ["Clap"] * len(out[::3])
    out[::5] = ["Stomp"] * len(out[::5])
    out[::15] = ["ClapStomp"] * len(out[::15])
    return out[1:]''',
  [(("range(1, n + 1)", "range(1, n)"), "off_by_one"), ('''
def clap_and_stomp(n):
    return ["Clap" if i % 3 == 0 else "Stomp" if i % 5 == 0 else "ClapStomp" if i % 15 == 0 else str(i) for i in range(1, n + 1)]''', "misread")],
  ["What do they say at 15?", "Build the word in two parts.", "Add Clap if 3 divides the number and Stomp if 5 does. If the word is still empty, use the number itself."],
  [[5], [1]], ["", ""], lambda: [[n] for n in (2, 3, 6, 9, 10, 14, 15, 16, 30, 10000)], ["1 <= n <= 10000"], "O(n)", "O(n)")

E("only-small-factors", "Only Small Factors", "others", "number-theory", "easy", "ugly-number",
  "A gear with `teeth` teeth can be built from small gears if its number can be divided down to 1 using only 2, 3 and 5. Return True if this works. The number 1 works, and 0 or negative numbers never do.",
  '''
def only_small_factors(teeth):
    if teeth <= 0:
        return False
    for factor in (2, 3, 5):
        while teeth % factor == 0:
            teeth //= factor
    return teeth == 1''', '''
def only_small_factors(teeth):
    return any(2 ** a * 3 ** b * 5 ** c == teeth for a in range(32) for b in range(21) for c in range(15))''',
  [(("while teeth % factor == 0:", "if teeth % factor == 0:"), "wrong_loop"), (("    if teeth <= 0:\n        return False\n", "    if teeth < 0:\n        return False\n"), "wrong_loop")],
  ["What is left of 14 after you take out all 2s?", "Divide as long as you can.", "Divide by 2 while it goes evenly, then by 3, then by 5. If 1 is left, there was no other factor. Check 0 first, or the loop never ends."],
  [[6], [14]], ["", "7 is left."], lambda: [[n] for n in (1, 0, -6, 2, 7, 8, 30, 900, 937351770, 1073741824, 11, 49)], ["-2³¹ <= teeth < 2³¹"], "O(log n)", "O(1)")

E("doubling-chain", "Doubling Chain", "others", "bit-tricks", "easy", "power-of-two",
  "You start with 1 and keep doubling. Return True if you reach exactly `n`, otherwise False. Try it without a loop.",
  '''
def doubling_chain(n):
    # Such a number has a single 1 in binary, and n - 1 flips it and all below.
    return n > 0 and n & (n - 1) == 0''', '''
def doubling_chain(n):
    k = 1
    while k < n:
        k *= 2
    return k == n''',
  [(("n > 0 and ", ""), "missed_empty"), ('''
def doubling_chain(n):
    return n % 2 == 0''', "misread")],
  ["How do 8 and 7 look in binary?", "A number in this chain has exactly one 1.", "`n & (n - 1)` removes the lowest 1. If nothing is left, there was only one. Rule out 0 and negative numbers."],
  [[16], [12]], ["", ""], lambda: [[n] for n in (1, 2, 0, -8, 3, 6, 64, 1073741824, 1073741823, 218)], ["-2³¹ <= n < 2³¹"], "O(1)", "O(1)")

E("last-word-spoken", "Last Word Spoken", "others", "text-matching", "easy", "length-of-last-word",
  "A speech is written as a text of letters and spaces, with at least one word. There may be several spaces between words and at both ends. Return the number of letters in the last word.",
  '''
def last_word_spoken(speech):
    end = len(speech) - 1
    while speech[end] == " ":
        end -= 1
    start = end
    while start >= 0 and speech[start] != " ":
        start -= 1
    return end - start''', '''
def last_word_spoken(speech):
    return len(speech.split()[-1])''',
  [('''
def last_word_spoken(speech):
    return len(speech.split(" ")[-1])''', "missed_empty"), (("return end - start", "return end - start - 1"), "off_by_one")],
  ["What stands at the very end of the text?", "Start from the end.", "Skip the spaces at the end. Then count letters until the next space or the start of the text."],
  [['Good morning'], ['  we sail   at  dawn  ']], ["", "dawn"], lambda: [["a"], ["a "], [" ab"], ["day"], ["x y z"], ["one   three "], ["luffy is still joyboy"], ["word " * 3000 + "end" + " " * 900], ["b" * 12000]], ["1 <= len(speech) <= 20000"], "O(n)", "O(1)")

E("stamp-and-repeat", "Stamp and Repeat", "others", "text-matching", "easy", "repeated-substring-pattern",
  "Could a border have been printed with one stamp, used at least two times in a row without gaps? Return True if `border` can be made this way from a shorter text, otherwise False.",
  '''
def stamp_and_repeat(border):
    # A repeating text appears inside its own double, away from both ends.
    return border in (border + border)[1:-1]''', '''
def stamp_and_repeat(border):
    n = len(border)
    return any(n % k == 0 and border[:k] * (n // k) == border for k in range(1, n // 2 + 1))''',
  [(("(border + border)[1:-1]", "border + border"), "off_by_one"), ('''
def stamp_and_repeat(border):
    half = len(border) // 2
    return border[:half] == border[half:]''', "misread")],
  ["How long can the stamp be?", "Its length divides the length of the border.", "Try every length that divides the whole length and check whether the first part, repeated, gives the border. Shorter: double the text, cut off the first and last letter, and look for the original in it."],
  [['toto'], ['tot']], ["The stamp is to.", ""], lambda: [["a"], ["aa"], ["ab"], ["aaa"], ["abcabcabcabc"], ["abaababaab"], ["abac"], ["aabaaba"]] + [["abcd" * 4000], ["ab" * 5000 + "a"]], ["1 <= len(border) <= 16000"], "O(n)", "O(n)")

E("shorten-the-words", "Shorten the Words", "others", "prefix-tree", "medium", "replace-words",
  "A secretary shortens notes. `roots` is a list of short words. Every word in the `note` that begins with a root is replaced by that root. If several roots fit, the shortest one is used. Other words stay. Words are separated by single spaces. Return the new note.",
  '''
def shorten_the_words(roots, note):
    tree = {}
    for root in roots:
        node = tree
        for letter in root:
            node = node.setdefault(letter, {})
        node["end"] = True

    def shorten(word):
        node = tree
        for i, letter in enumerate(word):
            if letter not in node:
                return word
            node = node[letter]
            # The first end on the way is the shortest root.
            if "end" in node:
                return word[:i + 1]
        return word

    return " ".join(shorten(word) for word in note.split())''', '''
def shorten_the_words(roots, note):
    return " ".join(min((r for r in roots if w.startswith(r)), key=len, default=w) for w in note.split())''',
  [('''
def shorten_the_words(roots, note):
    out = []
    for word in note.split():
        out.append(next((root for root in roots if word.startswith(root)), word))
    return " ".join(out)''', "misread")],
  ["For the word 'cattle', which letters do you need to read to find the root 'cat'?", "Store the roots letter by letter in a tree, so all are checked at once.", "Build a prefix tree of the roots and mark where one ends. For each word, walk down the tree letter by letter. At the first mark, cut the word there. If there is no branch, keep the word."],
  [[['sun', 'rain'], 'the sunny day had rainy hours'], [["catt", "cat"], "cattle"]], ["", "The shorter root wins."],
  lambda: [[["a"], "a"], [["b"], "a"], [["abc"], "ab"], [["a", "aa", "aaa"], "aaaa b aab"]] + [[[word(r(1, 3), "abc") for _ in range(k)], " ".join(word(r(1, 6), "abc") for _ in range(n))] for k, n in ((2, 4), (3, 8), (4, 15), (6, 40), (2, 90))] + [[[word(9, "abcd") for _ in range(900)], " ".join(word(12, "abcd") for _ in range(3000))]], ["1 <= len(roots) <= 900", "1 <= number of words <= 3000"], "O(total letters)", "O(letters in roots)")

E("search-box-tips", "Search Box Tips", "others", "prefix-tree", "medium", "search-suggestions-system",
  "A shop shows tips while a customer types. After each letter of `typed`, it shows up to three names from `goods` that begin with what is typed so far: the first three in dictionary order. All names are different. Return the list of tips for every letter.",
  '''
def search_box_tips(goods, typed):
    goods = sorted(goods)
    tips = []
    start = 0
    for i in range(1, len(typed) + 1):
        prefix = typed[:i]
        # Names with this beginning stand together in the sorted list.
        start = bisect_left(goods, prefix, start)
        tips.append([name for name in goods[start:start + 3] if name.startswith(prefix)])
    return tips''', '''
def search_box_tips(goods, typed):
    return [sorted(g for g in goods if g.startswith(typed[:i + 1]))[:3] for i in range(len(typed))]''',
  [(("    goods = sorted(goods)\n", ""), "wrong_order"), (("[name for name in goods[start:start + 3] if name.startswith(prefix)]", "goods[start:start + 3]"), "misread")],
  ["Where do all names that begin with 'mo' stand in a sorted list?", "Sort once. Each new letter only narrows the range.", "Sort the names. For every beginning, find the first name that is not before it with a binary search. The next three names are the tips, as long as they have this beginning. A prefix tree with stored tips works too."],
  [[['car', 'card', 'care', 'cat', 'cup'], 'care'], [["havana"], "tati"]], ["After c: car, card, care.", "Nothing ever fits."],
  lambda: [[["a"], "a"], [["ab", "a", "abc", "abcd"], "abx"]] + [[sorted({word(r(1, 5), "ab") for _ in range(n)}, key=lambda _: random.random()), word(m, "ab")] for n, m in ((4, 3), (8, 3), (12, 5), (25, 4), (40, 6), (60, 5))] + [[sorted({word(8, "abcde") for _ in range(9000)}, key=lambda w: w[::-1]), "abcdeabc"]], ["1 <= len(goods) <= 9000", "1 <= len(typed) <= 1000"], "O(n log n + letters · log n)", "O(n)")

E("word-built-by-letters", "Word Built Letter by Letter", "others", "prefix-tree", "medium", "longest-word-in-dictionary",
  "All words are in small letters. A word can be built if you can write it one letter at a time, adding at the end, and every step on the way is also in `words`. The first step is a single letter. Return the longest word that can be built. If several are equally long, return the one that comes first in the dictionary. Return an empty text if none can be built.",
  '''
def word_built_by_letters(words):
    built = {""}
    best = ""
    # In sorted order every beginning comes before the longer word.
    for word in sorted(words):
        if word[:-1] in built:
            built.add(word)
            if len(word) > len(best):
                best = word
    return best''', '''
def word_built_by_letters(words):
    ok = [w for w in words if all(w[:i] in words for i in range(1, len(w)))]
    return min(ok, key=lambda w: (-len(w), w), default="")''',
  [(("if len(word) > len(best):", "if len(word) >= len(best):"), "wrong_order"), (("            built.add(word)\n", ""), "misread"), ('''
def word_built_by_letters(words):
    return max(sorted(words), key=len, default="")''', "misread")],
  ["When you check 'world', what must you know about 'worl'?", "Check short words before long ones.", "Sort the words, so each beginning comes before its longer words. A word can be built if the word without its last letter could be built. Keep the longest one. Sorting also puts equal lengths in dictionary order."],
  [[['s', 'st', 'sto', 'ston', 'stone']], [['p', 'pl', 'pla', 'plan', 'plant', 'plane', 'tree']]], ["", "plant and plane are both possible."],
  lambda: [[["ab"]], [["a", "b"]], [["b", "ba", "a", "ab"]], [[]]] + [[sorted({word(r(1, 5), "ab") for _ in range(n)})] for n in (5, 9, 15, 30, 60)] + [[[("ab" * 20)[:k] for k in range(1, 39, 1)] + [word(9, "abcd") for _ in range(6000)]]], ["0 <= len(words) <= 7000"], "O(total letters · log n)", "O(total letters)")

E("loudest-pair", "Loudest Pair", "others", "bit-tricks", "medium", "maximum-xor-of-two-numbers-in-an-array",
  "Two sound waves with numbers a and b give a volume of `a ^ b` (xor). Return the largest volume you can get from two entries of `waves`. The same entry may be used for both, which gives 0.",
  '''
def loudest_pair(waves):
    best = 0
    for bit in range(30, -1, -1):
        fronts = {wave >> bit for wave in waves}
        # Try to get a 1 at this digit as well.
        wish = best * 2 + 1
        if any(front ^ wish in fronts for front in fronts):
            best = wish
        else:
            best *= 2
    return best''', '''
def loudest_pair(waves):
    return max(a ^ b for a in waves for b in waves)''',
  [(("range(30, -1, -1)", "range(30, 0, -1)"), "off_by_one"), ('''
def loudest_pair(waves):
    return max(waves) ^ min(waves)''', "misread")],
  ["Which binary digit of the result matters most?", "Decide the result digit by digit, from the front.", "Look only at the front digits of all numbers. Suppose the next digit of the result can be 1, and check with a set whether two fronts give this result: for a front f, look for f xor wish. Keep the digit if it works."],
  [[[4, 12, 7, 19]], [[7]]], ["12 ^ 19 = 31.", ""], lambda: [[[0]], [[2, 4]], [[1, 1]], [[8, 10, 2]], [[14, 70, 53, 83, 49]]] + [[ints(n, 0, t)] for n, t in ((4, 15), (9, 99), (30, 999), (90, 10**6))] + [[ints(18000, 0, 2**31 - 1)]], ["1 <= len(waves) <= 18000", "0 <= waves[i] < 2³¹"], "O(31 · n)", "O(n)")

E("robot-lawn-mower", "Robot Lawn Mower", "others", "simulation", "medium", "robot-bounded-in-circle",
  "A mower stands on an endless lawn and faces north. It repeats its `program` for ever: `G` drives one metre ahead, `L` turns left on the spot by 90 degrees and `R` turns right by 90 degrees. Return True if it always stays within some circle, and False if it gets further and further away.",
  '''
def robot_lawn_mower(program):
    x = y = 0
    dx, dy = 0, 1
    for step in program:
        if step == "G":
            x, y = x + dx, y + dy
        elif step == "L":
            dx, dy = -dy, dx
        else:
            dx, dy = dy, -dx
    # A new direction after one round bends the path back in the end.
    return (x, y) == (0, 0) or (dx, dy) != (0, 1)''', '''
def robot_lawn_mower(program):
    p, d = 0, 1j
    for step in program * 4:
        if step == "G":
            p += d
        else:
            d *= 1j if step == "L" else -1j
    return p == 0''',
  [((" or (dx, dy) != (0, 1)", ""), "misread"), (("(x, y) == (0, 0) or ", ""), "misread")],
  ["The mower ends the first round somewhere else but faces east. What happens after four rounds?", "Look only at the end of the first round: where it is and where it faces.", "Play one round. If it is back at the start, it stays near. If it faces another direction than north, the moves of up to four rounds cancel out. Only a move away while facing north goes on for ever."],
  [['GLLG'], ["GG"]], ["It comes back to the start.", ""], lambda: [["G"], ["L"], ["GL"], ["GLRG"], ["GLGLGGLGL"], ["RRGG"], ["GRRGRR"], ["GRGL"], ["LLGRL"]] + [[word(n, "GLR")] for n in (6, 9, 30)] + [["GLGR" * 4000]], ["1 <= len(program) <= 16000"], "O(n)", "O(1)")

E("small-backpack-cache", "Small Backpack", "others", "simulation", "medium", "lru-cache",
  "A backpack holds at most `size` things, each with a key and a value. `steps` is a list of actions:\n\n- `[\"put\", key, value]` stores the value under the key, or replaces the old value. If the backpack is then too full, the thing that was not used for the longest time falls out.\n- `[\"get\", key]` reads the value, or -1 if the key is not there.\n\nBoth putting and a successful reading count as using. Return the results of all `get` steps in order.",
  '''
def small_backpack(size, steps):
    # A dictionary keeps the order of insertion: the oldest use comes first.
    backpack = {}
    results = []
    for action, key, *value in steps:
        if action == "put":
            backpack.pop(key, None)
            backpack[key] = value[0]
            if len(backpack) > size:
                oldest = next(iter(backpack))
                del backpack[oldest]
        elif key in backpack:
            # Take it out and put it back, so it becomes the newest.
            backpack[key] = backpack.pop(key)
            results.append(backpack[key])
        else:
            results.append(-1)
    return results''', '''
def small_backpack(size, steps):
    items, out = [], []
    for step in steps:
        hit = next((i for i, (k, _) in enumerate(items) if k == step[1]), None)
        old = items.pop(hit) if hit is not None else None
        if step[0] == "put":
            items.append((step[1], step[2]))
            items = items[-size:]
        else:
            if old:
                items.append(old)
            out.append(old[1] if old else -1)
    return out''',
  [(("            backpack[key] = backpack.pop(key)\n", ""), "misread"), (("            backpack.pop(key, None)\n", ""), "misread"), (("if len(backpack) > size:", "if len(backpack) >= size:"), "off_by_one")],
  ["What must happen in memory when you only read a value?", "You need fast lookup by key, and the order of last use.", "A Python dictionary remembers insertion order. When a key is used, remove it and insert it again, so it moves to the end. The first key is then the one not used for the longest time. In other languages, combine a hash map with a doubly linked list."],
  [[2, [['put', 5, 10], ['put', 6, 20], ['put', 5, 11], ['put', 7, 30], ['get', 6], ['get', 5]]], [1, [["get", 5]]]], ["Storing 5 again makes 6 the oldest, so 7 pushes 6 out.", ""],
  lambda: [[1, [["put", 1, 5], ["put", 1, 6], ["get", 1]]], [2, [["put", 1, 1], ["put", 2, 2], ["put", 1, 9], ["put", 3, 3], ["get", 1], ["get", 2]]]] + [[s, [["put", r(1, k), r(1, 99)] if random.random() < .5 else ["get", r(1, k)] for _ in range(n)]] for s, k, n in ((1, 2, 8), (2, 4, 12), (3, 6, 30), (4, 6, 60), (3, 4, 90), (20, 30, 90), (500, 900, 9000))], ["1 <= size <= 500", "1 <= len(steps) <= 9000"], "O(1) per step", "O(size)")

E("cheque-in-words", "Cheque in Words", "others", "simulation", "hard", "integer-to-english-words",
  "A bank prints amounts in words. Return the whole number `amount` in English, each word with a capital letter and single spaces between words. Do not use \"and\" or hyphens. For example 1234 is `One Thousand Two Hundred Thirty Four`, and 0 is `Zero`.",
  '''
def cheque_in_words(amount):
    small = ("Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen "
             "Fifteen Sixteen Seventeen Eighteen Nineteen").split()
    tens = "- - Twenty Thirty Forty Fifty Sixty Seventy Eighty Ninety".split()

    def below_thousand(n):
        words = []
        if n >= 100:
            words += [small[n // 100], "Hundred"]
            n %= 100
        if n >= 20:
            words.append(tens[n // 10])
            n %= 10
        if n:
            words.append(small[n])
        return words

    if amount == 0:
        return "Zero"
    words = []
    # Every group of three digits is read the same way.
    for size, name in ((10 ** 9, "Billion"), (10 ** 6, "Million"), (1000, "Thousand"), (1, "")):
        if amount // size:
            words += below_thousand(amount // size) + [name] * (name != "")
            amount %= size
    return " ".join(words)''', '''
def cheque_in_words(amount):
    names = [(10**9, "Billion"), (10**6, "Million"), (1000, "Thousand"), (100, "Hundred"), (90, "Ninety"), (80, "Eighty"), (70, "Seventy"), (60, "Sixty"), (50, "Fifty"), (40, "Forty"), (30, "Thirty"), (20, "Twenty"), (19, "Nineteen"), (18, "Eighteen"), (17, "Seventeen"), (16, "Sixteen"), (15, "Fifteen"), (14, "Fourteen"), (13, "Thirteen"), (12, "Twelve"), (11, "Eleven"), (10, "Ten"), (9, "Nine"), (8, "Eight"), (7, "Seven"), (6, "Six"), (5, "Five"), (4, "Four"), (3, "Three"), (2, "Two"), (1, "One")]
    if amount == 0:
        return "Zero"
    for v, w in names:
        if amount >= v:
            front = cheque_in_words(amount // v) + " " if v >= 100 else ""
            return front + w + (" " + cheque_in_words(amount % v) if amount % v else "")''',
  [(("if n >= 20:", "if n > 20:"), "off_by_one"), (('    if amount == 0:\n        return "Zero"\n', ""), "missed_empty")],
  ["How do you read 123 456? Which part is the same both times?", "Split the number into groups of three digits.", "Write a helper for numbers below 1000: hundreds, then tens, then the rest, with own names below 20. Use it for billions, millions, thousands and the rest, and skip groups that are 0."],
  [[1234], [1000010]], ["", "One Million Ten"], lambda: [[n] for n in (0, 5, 10, 13, 20, 21, 100, 101, 110, 999, 1000, 20000, 12345, 1234567, 1000000000, 2147483647)], ["0 <= amount < 2³¹"], "O(1)", "O(1)")

E("newspaper-column", "Newspaper Column", "others", "simulation", "hard", "text-justification",
  "Set the `words` of an article in lines of exactly `width` characters. Put as many words as possible on each line, with at least one space between them. Spread the extra spaces as evenly as possible between the words. If they do not divide evenly, the gaps further left get one more. The last line, and any line with a single word, is filled with spaces at the end instead. Return the lines.",
  '''
def newspaper_column(words, width):
    lines = []
    line, letters = [], 0
    for word in words:
        # len(line) is the number of single spaces a further word would need.
        if letters + len(line) + len(word) > width:
            gaps = max(1, len(line) - 1)
            for i in range(width - letters):
                # Hand out spaces one by one, from left to right.
                line[i % gaps] += " "
            lines.append("".join(line))
            line, letters = [], 0
        line.append(word)
        letters += len(word)
    lines.append(" ".join(line).ljust(width))
    return lines''', '''
def newspaper_column(words, width):
    out, i = [], 0
    while i < len(words):
        j = i + 1
        while j < len(words) and len(" ".join(words[i:j + 1])) <= width:
            j += 1
        row = words[i:j]
        if j == len(words) or len(row) == 1:
            out.append(" ".join(row).ljust(width))
        else:
            q, m = divmod(width - sum(map(len, row)), len(row) - 1)
            out.append("".join(w + " " * (q + (k < m)) for k, w in enumerate(row[:-1])) + row[-1])
        i = j
    return out''',
  [(("gaps = max(1, len(line) - 1)", "gaps = len(line)"), "off_by_one"), (("> width:", ">= width:"), "off_by_one"), ((".ljust(width)", ""), "misread")],
  ["How do you know that a word does not fit on the line any more?", "First collect the words of a line, then share out the spaces.", "Add words while their letters and one space each still fit. When a line is full, hand out the missing spaces one at a time to the gaps from left to right, again and again. Treat the last line on its own."],
  [[['Rain', 'falls', 'on', 'the', 'old', 'red', 'roof'], 14], [["a", "bc"], 4]], ["", "The words fill the last line exactly, so no spaces are added."],
  lambda: [[["x"], 1], [["x"], 5], [["ab", "cd"], 2], [["a", "b", "c", "d"], 3], [["what", "must", "be", "acknowledgment", "shall", "be"], 16]] + [[[word(r(1, 6)) for _ in range(n)], w] for n, w in ((5, 8), (9, 12), (20, 15), (40, 30), (60, 7))] + [[[word(r(1, 9)) for _ in range(5000)], 60]], ["1 <= len(words) <= 5000", "No word is longer than width"], "O(total letters)", "O(total letters)")

E("dial-one-step", "Dial One Step at a Time", "others", "bit-tricks", "medium", "gray-code",
  "A dial has `n` lamps and must show all 2ⁿ patterns of on and off, one after the other. From one pattern to the next only one lamp may change, also from the last back to the first. Write each pattern as a number in binary, with lamp k worth 2ᵏ. Build the list like this: start with `[0]`. For each further lamp, repeat the list backwards with the new lamp on. Return the final list.",
  '''
def dial_one_step(n):
    patterns = [0]
    for lamp in range(n):
        # Going back through the list keeps each step at one change.
        patterns += [pattern + 2 ** lamp for pattern in reversed(patterns)]
    return patterns''', '''
def dial_one_step(n):
    return [i ^ (i >> 1) for i in range(2 ** n)]''',
  [(("reversed(patterns)", "patterns"), "misread"), (("range(n)", "range(1, n + 1)"), "off_by_one")],
  ["You have a good list for 2 lamps. How do you get one for 3?", "Use the same list twice, once with the new lamp off and once on.", "If you repeat the list in the same order, the join changes several lamps. Backwards, the pattern at the join is the same except for the new lamp."],
  [[2], [1]], ["00, 01, 11, 10.", ""], lambda: [[n] for n in (0, 3, 4, 5, 6, 7, 8, 9, 10, 14)], ["0 <= n <= 14"], "O(2ⁿ)", "O(2ⁿ)")
