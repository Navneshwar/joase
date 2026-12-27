"""Original problems for binary search and stack."""
import random
r = random.randint
P = []
def E(id, title, topic, method, level, slug, statement, solution, second, wrong, hints, shown, whys, more, limits, time, space, **k):
    P.append(dict(id=id, title=title, topic=topic, method=method, level=level, leetcode=slug, statement=statement, solution=solution, second=second,
                  wrong=wrong, hints=hints, shown=shown, whys=whys, more=more, limits=limits, time=time, space=space, **k))
def ints(n, a, b): return [r(a, b) for _ in range(n)]
def word(n, letters="abc"): return "".join(random.choice(letters) for _ in range(n))
def brackets(n):
    """A correct bracket text with n pairs."""
    text, opened, left = "", 0, n
    while left or opened:
        if left and (not opened or random.random() < .55):
            text, opened, left = text + "(", opened + 1, left - 1
        else:
            text, opened = text + ")", opened - 1
    return text

# Binary search
E("ferry-in-days", "Ferry in Time", "binary-search", "search-the-answer", "medium", "capacity-to-ship-packages-within-d-days",
  "Crates wait at a harbour in a fixed order, and `crates[i]` is the weight of crate i. One ferry leaves each day. It takes the next crates in order as long as their total weight is at most its limit. Return the smallest weight limit that brings all crates across within `days` days.",
  '''
def ferry_in_time(crates, days):
    def trips(limit):
        count, load = 1, 0
        for crate in crates:
            if load + crate > limit:
                count += 1
                load = 0
            load += crate
        return count

    # The heaviest crate must fit. One trip with everything is always enough.
    low, high = max(crates), sum(crates)
    while low < high:
        middle = (low + high) // 2
        if trips(middle) <= days:
            high = middle
        else:
            low = middle + 1
    return low''', '''
def ferry_in_time(crates, days):
    @lru_cache(None)
    def best(i, d):
        if d == 1:
            return sum(crates[i:])
        if i == len(crates):
            return 0
        return min(max(sum(crates[i:j]), best(j, d - 1)) for j in range(i + 1, len(crates) + 1))
    return best(0, days)''',
  [(("low, high = max(crates), sum(crates)", "low, high = 1, sum(crates)"), "wrong_start"), (("low = middle + 1", "low = middle"), "wrong_loop")],
  ["If a limit of 20 is enough, is 21 enough as well?", "Search for the limit, not for a crate.", "Every limit from the answer upward works, every one below fails. Start between the heaviest crate and the total weight. Test the middle by loading ferries greedily, and keep the half with the border."],
  [[[3, 1, 4, 1, 5], 3], [[7], 4]], ["3 1, then 4 1, then 5: the limit is 5.", ""],
  lambda: [[[3, 3], 1], [[3, 3], 2], [[1, 9, 1], 3], [[1, 9, 1], 2]] + [[ints(n, 1, 20), r(1, n)] for n in (4, 6, 9, 14, 25)] + [[ints(20000, 1, 500), 90]], ["1 <= len(crates) <= 20000", "1 <= days"], "O(n log(total weight))", "O(1)")

E("carousel-with-twins", "Carousel With Twins", "binary-search", "binary-search", "medium", "search-in-rotated-sorted-array-ii",
  "Horses on a carousel had numbers sorted from small to large, and equal numbers are allowed. Then the carousel turned by an unknown number of places. Given the list `horses` as it looks now, return True if `number` is on one of them.",
  '''
def carousel_with_twins(horses, number):
    left, right = 0, len(horses) - 1
    while left <= right:
        middle = (left + right) // 2
        if horses[middle] == number:
            return True
        if horses[left] == horses[middle] == horses[right]:
            # Equal ends hide where the break is, so step inward.
            left += 1
            right -= 1
        elif horses[left] <= horses[middle]:
            if horses[left] <= number < horses[middle]:
                right = middle - 1
            else:
                left = middle + 1
        elif horses[middle] < number <= horses[right]:
            left = middle + 1
        else:
            right = middle - 1
    return False''', '''
def carousel_with_twins(horses, number):
    return number in horses''',
  [(("        if horses[left] == horses[middle] == horses[right]:\n            # Equal ends hide where the break is, so step inward.\n            left += 1\n            right -= 1\n        elif", "        if"), "misread"), (("while left <= right:", "while left < right:"), "wrong_loop")],
  ["Cut the list in the middle. What is true for at least one half?", "One half is always sorted. Equal numbers can hide which one.", "If the left end is not above the middle, the left half is sorted. Check whether the number lies in its range, else go to the other half. If both ends equal the middle, you cannot tell, so move both ends in by one."],
  [[[4, 6, 6, 1, 1, 3, 4], 1], [[3, 1], 2]], ["", ""],
  lambda: [[[], 5], [[1], 1], [[1, 0, 1, 1, 1], 0], [[1, 1, 1, 1, 0, 1], 0], [[2, 2, 2, 3, 2], 3], [[1, 3], 3]] + [(lambda a, k, x: [a[k:] + a[:k], x])(sorted(ints(n, 0, n // 2)), r(0, n - 1), r(0, n // 2)) for n in (4, 6, 9, 15, 40, 90)] + [[list(range(9000, 18000)) + list(range(9000)), 18000]], ["0 <= len(horses) <= 18000"], "O(log n), O(n) if many are equal", "O(1)")

E("any-hill", "Any Hill on the Trail", "binary-search", "binary-search", "medium", "find-peak-element",
  "`trail` lists heights along a path. Two neighbours are never equal. The ground before the first and after the last place counts as very deep. Look for a hill, a place higher than both its neighbours, in this way: look at the middle place `(left + right) // 2`, and keep the right part if the next place is higher, otherwise the left part with the middle. Return the index you end at.",
  '''
def any_hill(trail):
    left, right = 0, len(trail) - 1
    while left < right:
        middle = (left + right) // 2
        # Walking uphill always leads to a hill.
        if trail[middle] < trail[middle + 1]:
            left = middle + 1
        else:
            right = middle
    return left''', '''
def any_hill(trail):
    def look(a, b):
        if a == b:
            return a
        m = (a + b) // 2
        return look(m + 1, b) if trail[m + 1] > trail[m] else look(a, m)
    return look(0, len(trail) - 1)''',
  [('''
def any_hill(trail):
    return trail.index(max(trail))''', "misread"), (("right = middle", "right = middle - 1"), "off_by_one")],
  ["You stand on a slope. In which direction is there certainly a hill?", "Half of the path can be dropped with one comparison.", "Compare the middle with the next place. If the path goes up, a hill lies to the right. If it goes down, the middle itself or something on its left is a hill. Repeat until one place is left."],
  [[[4, 6, 9, 7]], [[1, 5, 1, 7, 2, 9, 3]]], ["Place 2 is higher than both sides.", "The search looks at places 3, 1 and 0, and ends at place 1."],
  lambda: [[[4]], [[1, 2]], [[2, 1]], [[3, 2, 1]], [[1, 2, 3, 4]], [[5, 1, 2, 1, 0, 9]]] + [[random.sample(range(3 * n), n)] for n in (5, 9, 20, 60)] + [[random.sample(range(99999), 20000)]], ["1 <= len(trail) <= 20000"], "O(log n)", "O(1)")

E("lonely-glove", "Lonely Glove", "binary-search", "binary-search", "medium", "single-element-in-a-sorted-array",
  "Gloves lie sorted by number. Every number appears exactly twice, side by side, except one glove that has no partner. Return its number. Look at far fewer gloves than there are.",
  '''
def lonely_glove(gloves):
    left, right = 0, len(gloves) - 1
    while left < right:
        middle = (left + right) // 2
        # Compare from the first place of a pair, which is even.
        if middle % 2 == 1:
            middle -= 1
        if gloves[middle] == gloves[middle + 1]:
            left = middle + 2
        else:
            right = middle
    return gloves[left]''', '''
def lonely_glove(gloves):
    return next(g for g in gloves if gloves.count(g) == 1)''',
  [(("        if middle % 2 == 1:\n            middle -= 1\n", ""), "misread"), (("left = middle + 2", "left = middle + 1"), "off_by_one")],
  ["At which places does each pair start before the lonely glove? And after it?", "Before it, pairs start at even places. After it, at odd ones.", "Take an even middle place and compare it with the next glove. If they are equal, everything up to there is complete, so go right. If not, the lonely glove is here or on the left."],
  [[[1, 1, 2, 3, 3]], [[4, 5, 5]]], ["", ""], lambda: [[[7]], [[1, 1, 9]], [[1, 1, 2, 2, 3]]] + [(lambda a, x: [sorted(a * 2 + [x + .0 if False else x])])(random.sample(range(0, 10 * n, 2), n), 2 * r(0, 5 * n) + 1) for n in (2, 3, 5, 9, 20, 45)] + [[sorted(list(range(0, 20000, 2)) * 2 + [7777])]], ["1 <= len(gloves) <= 20001, always odd"], "O(log n)", "O(1)")

E("nearest-house-numbers", "Nearest House Numbers", "binary-search", "binary-search", "medium", "find-k-closest-elements",
  "`houses` is a sorted list of house numbers on one street. A postman at number `here` wants the `count` houses nearest to him. If two houses are equally far, he prefers the smaller number. Return the chosen numbers from small to large.",
  '''
def nearest_house_numbers(houses, count, here):
    # Search for the first house of the group, not for one house.
    left, right = 0, len(houses) - count
    while left < right:
        middle = (left + right) // 2
        if here - houses[middle] > houses[middle + count] - here:
            left = middle + 1
        else:
            right = middle
    return houses[left:left + count]''', '''
def nearest_house_numbers(houses, count, here):
    return sorted(sorted(houses, key=lambda h: (abs(h - here), h))[:count])''',
  [(("> houses[middle + count] - here", ">= houses[middle + count] - here"), "wrong_order"), (("right = 0, len(houses) - count", "right = 0, len(houses) - 1 - count"), "off_by_one")],
  ["Do the chosen houses stand next to each other?", "They form one run in the list, so you only need its start.", "Compare the first house of a run with the one just after its end. If the later one is strictly nearer, the run must start further right. Otherwise it starts here or further left."],
  [[[2, 4, 6, 8, 10], 2, 6], [[1, 4, 9], 1, 20]], ["4 and 8 are equally far, so 4 is taken.", ""],
  lambda: [[[5], 1, 1], [[1, 3], 1, 2], [[1, 3, 5, 7], 2, 4], [[1, 2], 2, 0]] + [[sorted(random.sample(range(n * 4), n)), r(1, n), r(0, 4 * n)] for n in (4, 7, 12, 30, 90)] + [[sorted(random.sample(range(99999), 15000)), 6000, 40000]], ["1 <= count <= len(houses) <= 15000"], "O(log n + count)", "O(1) besides the answer")

E("shy-campers", "Shy Campers", "binary-search", "search-the-answer", "medium", "magnetic-force-between-two-balls",
  "`spots` lists the positions of free camping spots along a river, in no special order. `tents` groups want to camp as far apart as possible. Return the largest distance `d` so that all tents can be placed with at least `d` between any two of them.",
  '''
def shy_campers(spots, tents):
    spots = sorted(spots)

    def fits(distance):
        placed, last = 1, spots[0]
        for spot in spots:
            if spot - last >= distance:
                placed += 1
                last = spot
        return placed >= tents

    low, high = 1, spots[-1] - spots[0]
    while low < high:
        # Round up, or low would stay where it is.
        middle = (low + high + 1) // 2
        if fits(middle):
            low = middle
        else:
            high = middle - 1
    return low''', '''
def shy_campers(spots, tents):
    return max(min(b - a for a, b in zip(c, c[1:])) for c in combinations(sorted(spots), tents))''',
  [(("(low + high + 1) // 2", "(low + high) // 2"), "wrong_loop"), (("    spots = sorted(spots)\n", ""), "misread")],
  ["Is it easy to check whether a distance of 5 is possible?", "If 5 is possible, so is 4. Search for the border.", "Sort the spots. To test a distance, put the first tent on the first spot and each next one on the first spot far enough away. Search between 1 and the full width for the largest distance that fits all tents."],
  [[[1, 2, 8, 4, 9], 3], [[5, 1], 2]], ["Tents at 1, 4 and 8, for example.", ""], lambda: [[[1, 2, 3], 3], [[1, 2, 3], 2], [[1, 100, 101], 2]] + [[random.sample(range(1, 9 * n), n), t] for n, t in ((4, 3), (6, 3), (8, 4), (10, 5), (12, 2), (14, 3))] + [[random.sample(range(1, 900000), 15000), 700]], ["2 <= tents <= len(spots) <= 15000", "All positions are different"], "O(n log(width))", "O(n)")

E("bouquet-orders", "Bouquet Orders", "binary-search", "search-the-answer", "medium", "minimum-number-of-days-to-make-m-bouquets",
  "Flower i in a row opens on day `opens[i]`. A bouquet needs `size` open flowers that stand next to each other, and every flower can be used once. Return the first day on which `bouquets` bouquets can be made, or -1 if there are too few flowers.",
  '''
def bouquet_orders(opens, bouquets, size):
    if bouquets * size > len(opens):
        return -1

    def ready(day):
        made = run = 0
        for opened in opens:
            run = run + 1 if opened <= day else 0
            if run == size:
                made += 1
                run = 0
        return made >= bouquets

    low, high = min(opens), max(opens)
    while low < high:
        middle = (low + high) // 2
        if ready(middle):
            high = middle
        else:
            low = middle + 1
    return low''', '''
def bouquet_orders(opens, bouquets, size):
    for day in sorted(set(opens)):
        text = "".join("x" if o <= day else " " for o in opens)
        if sum(len(part) // size for part in text.split()) >= bouquets:
            return day
    return -1''',
  [(("                run = 0\n", ""), "misread"), (("    if bouquets * size > len(opens):\n        return -1\n", ""), "missed_empty")],
  ["If you can deliver on day 10, can you deliver on day 11?", "Guess a day and check it in one walk.", "For a given day walk along the row and count open neighbours. Each full run of the right size gives a bouquet and starts again. Search for the first day that gives enough."],
  [[[2, 9, 4, 9, 1], 3, 1], [[1, 10, 3], 2, 2]], ["On day 4 the flowers with 2, 4 and 1 are open.", "Four flowers are needed."],
  lambda: [[[5], 1, 1], [[5, 5], 1, 2], [[7, 7, 7, 7, 12, 7, 7], 2, 3], [[1, 2, 3, 4], 2, 2]] + [[ints(n, 1, 40), b, s] for n, b, s in ((5, 2, 2), (8, 2, 3), (12, 5, 2), (30, 4, 5), (80, 9, 4))] + [[ints(20000, 1, 10**6), 2000, 5]], ["1 <= len(opens) <= 20000", "1 <= bouquets", "1 <= size"], "O(n log(days))", "O(1)")

E("strong-tea-pairs", "Strong Tea", "binary-search", "binary-search", "medium", "successful-pairs-of-spells-and-potions",
  "The strength of a tea is the strength of the leaves times the heat of the water. For each kind of leaves in `leaves`, count the kettles in `kettles` that give a tea of at least `goal`. Return the counts in the order of `leaves`. All numbers are positive.",
  '''
def strong_tea(leaves, kettles, goal):
    kettles = sorted(kettles)
    counts = []
    for leaf in leaves:
        left, right = 0, len(kettles)
        while left < right:
            middle = (left + right) // 2
            if leaf * kettles[middle] >= goal:
                right = middle
            else:
                left = middle + 1
        # Every kettle from left onward is hot enough.
        counts.append(len(kettles) - left)
    return counts''', '''
def strong_tea(leaves, kettles, goal):
    return [sum(leaf * k >= goal for k in kettles) for leaf in leaves]''',
  [((">= goal", "> goal"), "off_by_one"), (("left, right = 0, len(kettles)", "left, right = 0, len(kettles) - 1"), "off_by_one")],
  ["If one kettle is hot enough, what about all hotter ones?", "Sort the kettles once and search in them for every leaf.", "In the sorted list, all kettles that are too cool come first. Find the first one that is good enough by halving. Everything from there to the end counts."],
  [[[3, 1, 6], [2, 4, 5, 9], 12], [[2], [1], 9]], ["3 needs a heat of 4 or more: three kettles.", ""], lambda: [[[1], [7], 7], [[3, 3], [2, 2, 2], 6]] + [[ints(n, 1, 9), ints(m, 1, 9), r(5, 50)] for n, m in ((3, 3), (5, 4), (8, 8), (20, 30), (50, 70), (90, 3))] + [[ints(12000, 1, 999), ints(12000, 1, 999), 90000]], ["1 <= len(leaves), len(kettles) <= 12000"], "O((n + m) log m)", "O(m)")

E("next-bus-letter", "Next Bus Letter", "binary-search", "binary-search", "easy", "find-smallest-letter-greater-than-target",
  "Bus lines have letters, and `lines` is sorted from a to z. Letters may repeat. Return the first letter that comes after `mine` in the alphabet. If there is none, start again and return the first letter of the list.",
  '''
def next_bus_letter(lines, mine):
    left, right = 0, len(lines)
    while left < right:
        middle = (left + right) // 2
        if lines[middle] > mine:
            right = middle
        else:
            left = middle + 1
    # left can stand just after the end. The remainder leads back to 0.
    return lines[left % len(lines)]''', '''
def next_bus_letter(lines, mine):
    return min((c for c in lines if c > mine), default=lines[0])''',
  [(("lines[left % len(lines)]", "lines[left]"), "missed_empty"), (("> mine:", ">= mine:"), "off_by_one")],
  ["What should you return if your letter is the last one?", "Find the border between letters up to yours and letters after yours.", "Halve the list. If the middle letter is after yours, the answer is there or to the left. Otherwise it is to the right. If you run off the end, take the first letter."],
  [[['b', 'g', 'm'], 'd'], [["b", "d"], "z"]], ["", "Nothing comes after z, so start again."], lambda: [[["a"], "a"], [["a", "b"], "a"], [["x", "x", "y"], "x"], [["c", "f"], "a"]] + [[sorted(word(n, "abcdefghijklmnopqrstuvwxyz")), word(1, "aghmz")] for n in (3, 5, 8, 15, 40)] + [[["a"] * 15000 + ["b"], "a"]], ["1 <= len(lines) <= 20000"], "O(log n)", "O(1)")

E("square-patio", "Square Patio", "binary-search", "binary-search", "easy", "valid-perfect-square",
  "You have `tiles` square tiles. Return True if you can lay a full square patio with all of them, none left over. Do not use a square root.",
  '''
def square_patio(tiles):
    low, high = 1, tiles
    while low <= high:
        side = (low + high) // 2
        if side * side == tiles:
            return True
        if side * side < tiles:
            low = side + 1
        else:
            high = side - 1
    return False''', '''
def square_patio(tiles):
    odd = 1
    while tiles > 0:
        tiles -= odd
        odd += 2
    return tiles == 0''',
  [(("while low <= high:", "while low < high:"), "wrong_loop"), (("low, high = 1, tiles", "low, high = 1, tiles // 2"), "missed_empty")],
  ["If a side of 10 uses too many tiles, do you have to try 11?", "Guess the side by halving.", "Search the side between 1 and the number of tiles. Multiply the middle by itself, and go lower or higher until you hit the number or run out of sides."],
  [[16], [14]], ["4 by 4.", ""], lambda: [[n] for n in (1, 2, 3, 4, 9, 15, 25, 99, 100, 2147395600, 2147483647, 808201)], ["1 <= tiles <= 2³¹ - 1"], "O(log n)", "O(1)")

E("tidy-spice-rack", "Tidy Spice Rack", "binary-search", "binary-search", "medium", "search-a-2d-matrix-ii",
  "Spice jars stand on a rack. In each row of `rack` the numbers grow from left to right, and in each column from top to bottom. A row may start lower than the row above ended. Return True if `jar` is on the rack.",
  '''
def tidy_spice_rack(rack, jar):
    row, col = 0, len(rack[0]) - 1
    while row < len(rack) and col >= 0:
        here = rack[row][col]
        if here == jar:
            return True
        if here > jar:
            # Everything below in this column is even larger.
            col -= 1
        else:
            row += 1
    return False''', '''
def tidy_spice_rack(rack, jar):
    return any(jar in row for row in rack)''',
  [('''
def tidy_spice_rack(rack, jar):
    for row in rack:
        if row[0] <= jar <= row[-1]:
            return jar in row
    return False''', "misread"), (("col >= 0", "col > 0"), "off_by_one")],
  ["Which corner tells you something whether it is too large or too small?", "Start at the top right corner.", "At the top right, everything to the left is smaller and everything below is larger. If the number there is too large, drop the column. If it is too small, drop the row."],
  [[[[2, 5, 9], [4, 8, 11], [6, 10, 15]], 8], [[[1, 3], [2, 5]], 4]], ["", ""],
  lambda: [[[[5]], 5], [[[5]], 1], [[[1, 2, 3]], 1], [[[1], [2]], 2]] + [[[[3 * a + 2 * b + a * b for b in range(w)] for a in range(h)], x] for h, w, x in ((3, 4, 13), (5, 5, 14), (6, 9, 31), (9, 6, 1), (20, 20, 219))] + [[[[2 * a + 2 * b for b in range(130)] for a in range(130)], 301]], ["1 <= rows, columns <= 130"], "O(rows + columns)", "O(1)")

E("missing-seat-number", "Missing Seat Number", "binary-search", "binary-search", "easy", "kth-missing-positive-number",
  "Seats in a hall are numbered 1, 2, 3 and so on without end. `taken` is a sorted list of different seats that are taken. Return the number of the `k`-th free seat.",
  '''
def missing_seat_number(taken, k):
    left, right = 0, len(taken)
    while left < right:
        middle = (left + right) // 2
        # Without gaps, seat number middle + 1 would stand here.
        free_before = taken[middle] - (middle + 1)
        if free_before >= k:
            right = middle
        else:
            left = middle + 1
    return left + k''', '''
def missing_seat_number(taken, k):
    seat, busy = 0, set(taken)
    while k:
        seat += 1
        k -= seat not in busy
    return seat''',
  [(("if free_before >= k:", "if free_before > k:"), "off_by_one"), (("- (middle + 1)", "- middle"), "off_by_one")],
  ["Seat 11 stands at place 4 of the list, counted from 0. How many seats before it are free?", "The number of free seats before each taken one never goes down.", "Before `taken[i]` there are `taken[i] - (i + 1)` free seats. Find the first place where this is at least k. The answer is that place plus k."],
  [[[1, 4, 6, 7], 3], [[1, 2], 1]], ["Free are 2, 3 and 5.", ""], lambda: [[[], 3], [[1], 1], [[2], 1], [[5], 4], [[5], 5]] + [[sorted(random.sample(range(1, 4 * n), n)), r(1, 3 * n)] for n in (3, 6, 12, 40, 90)] + [[list(range(1, 20001)), 5]], ["0 <= len(taken) <= 20000", "1 <= k"], "O(log n)", "O(1)")

E("shop-shares", "Fair Shop Shares", "binary-search", "search-the-answer", "medium", "minimized-maximum-of-products-distributed-to-any-store",
  "A factory has several kinds of goods, `amounts[i]` pieces of kind i. They go to `shops` shops. Each shop gets pieces of one kind only, or nothing. Everything must be given away. Return the smallest possible size of the largest share that a shop receives. There are at least as many shops as kinds.",
  '''
def fair_shop_shares(amounts, shops):
    low, high = 1, max(amounts)
    while low < high:
        share = (low + high) // 2
        # Round up: a rest needs a shop of its own.
        needed = sum((amount + share - 1) // share for amount in amounts)
        if needed <= shops:
            high = share
        else:
            low = share + 1
    return low''', '''
def fair_shop_shares(amounts, shops):
    heap = [(-a, a, 1) for a in amounts]
    heapify(heap)
    for _ in range(shops - len(amounts)):
        _, a, k = heappop(heap)
        heappush(heap, (-ceil(a / (k + 1)), a, k + 1))
    return -heap[0][0]''',
  [(("(amount + share - 1) // share", "amount // share"), "off_by_one")],
  ["If no shop may get more than 5 pieces, how many shops does a kind with 11 pieces need?", "Guess the largest share and count the shops it needs.", "A share size works if the shops needed for all kinds, each rounded up, are not more than you have. Larger sizes work too. Search for the smallest one."],
  [[[11, 6], 6], [[7], 1]], ["11 as 3 3 3 2 and 6 as 3 3.", ""], lambda: [[[1], 1], [[1, 1], 5], [[15, 10, 10], 7], [[100000], 1]] + [[ints(n, 1, 50), n + r(0, 2 * n)] for n in (2, 4, 7, 15, 40)] + [[ints(15000, 1, 100000), 40000]], ["1 <= len(amounts) <= 15000", "len(amounts) <= shops"], "O(n log(largest amount))", "O(1)")

E("price-tag-history", "Price Tag History", "binary-search", "binary-search", "medium", "time-based-key-value-store",
  "A shop keeps old price tags in `tags`, a list of `[time, price]` sorted by time, with no time twice. For each time in `questions`, find the price that was valid then: the one with the latest time that is not after the question. Return the prices in order, with -1 where no tag existed yet.",
  '''
def price_tag_history(tags, questions):
    prices = []
    for time in questions:
        left, right = 0, len(tags)
        while left < right:
            middle = (left + right) // 2
            if tags[middle][0] <= time:
                left = middle + 1
            else:
                right = middle
        # left is the first tag that is too new.
        prices.append(tags[left - 1][1] if left > 0 else -1)
    return prices''', '''
def price_tag_history(tags, questions):
    return [next((p for t, p in reversed(tags) if t <= q), -1) for q in questions]''',
  [((" if left > 0 else -1", ""), "missed_empty"), (("tags[middle][0] <= time", "tags[middle][0] < time"), "off_by_one")],
  ["Which tag comes right after the one you want?", "Find the first tag that is too new and go back one step.", "Halve the list of tags. If the middle tag is not after the question, the border lies to the right, else to the left. The tag just before the border is the answer. If there is none, return -1."],
  [[[[1, 20], [4, 25]], [3, 4, 9]], [[[5, 10]], [2]]], ["At time 3 the tag from time 1 is valid.", "Too early."],
  lambda: [[[], [1]], [[[1, 5]], []]] + [[[[t, r(1, 99)] for t in sorted(random.sample(range(1, 5 * n), n))], ints(q, 0, 5 * n)] for n, q in ((1, 5), (2, 5), (4, 9), (9, 9), (20, 30), (60, 40), (90, 90))] + [[[[t * 2, r(1, 99)] for t in range(7000)], ints(9000, 0, 14000)]], ["0 <= len(tags) <= 7000", "0 <= len(questions) <= 9000"], "O(q log n)", "O(1) besides the answer")

# Stack
E("taller-to-the-right", "Taller to the Right", "stack", "monotonic-stack", "easy", "next-greater-element-i",
  "Children stand in a row, and `row` lists their heights, all different. For each height in `asked`, all of which are in the row, find the first taller child to the right. Return those heights in the order of `asked`, with -1 where nobody taller follows.",
  '''
def taller_to_the_right(asked, row):
    taller = {}
    waiting = []
    for height in row:
        # Everyone smaller has just found the first taller child.
        while waiting and waiting[-1] < height:
            taller[waiting.pop()] = height
        waiting.append(height)
    return [taller.get(height, -1) for height in asked]''', '''
def taller_to_the_right(asked, row):
    return [next((h for h in row[row.index(a):] if h > a), -1) for a in asked]''',
  [(("while waiting and waiting[-1] < height:", "if waiting and waiting[-1] < height:"), "wrong_loop"), ('''
def taller_to_the_right(asked, row):
    return [max((h for h in row[row.index(a):] if h > a), default=-1) for a in asked]''', "misread")],
  ["Which children still wait for someone taller when the next child comes?", "The waiting ones stand from tall to small, so a stack fits.", "Go along the row with a stack of children who wait. A new child answers for everyone smaller on top of the stack. Then this child waits too. Look up the asked heights at the end."],
  [[[6, 2, 3], [2, 6, 5, 3]], [[5], [5]]], ["After 6 and 3 nobody is taller. After 2 comes 6.", ""], lambda: [[[1], [1, 2]], [[2], [2, 1]], [[], [3]]] + [(lambda a: [random.sample(a, r(1, len(a))), a])(random.sample(range(1, 3 * n), n)) for n in (3, 5, 8, 14, 40, 90)] + [[list(range(9000, 0, -1)), list(range(9000, 0, -1))]], ["0 <= len(asked) <= len(row) <= 9000"], "O(n)", "O(n)")

E("round-table-tall", "Round Table", "stack", "monotonic-stack", "medium", "next-greater-element-ii",
  "Guests sit at a round table, and `ages` lists their ages in order. After the last guest comes the first again. For each guest, find the first older guest when you go round the table to the right, at most once around. Return those ages, with -1 for a guest who has no older one.",
  '''
def round_table(ages):
    size = len(ages)
    older = [-1] * size
    waiting = []
    # Go round twice, so guests at the end can look past the start.
    for i in range(2 * size):
        age = ages[i % size]
        while waiting and ages[waiting[-1]] < age:
            older[waiting.pop()] = age
        if i < size:
            waiting.append(i)
    return older''', '''
def round_table(ages):
    n = len(ages)
    return [next((ages[(i + d) % n] for d in range(1, n) if ages[(i + d) % n] > ages[i]), -1) for i in range(n)]''',
  [(("range(2 * size)", "range(size)"), "misread"), (("< age:", "<= age:"), "off_by_one")],
  ["What is different for the last guest?", "Pretend the list comes twice in a row.", "Keep a stack of guests who wait for someone older. Go round twice, and only add guests in the first round. In the second round the first guests answer for those who still wait."],
  [[[5, 9, 5]], [[5, 4, 3]]], ["The last guest finds 9 after passing the first.", "Going round, everyone but the oldest finds 5."], lambda: [[[]], [[7]], [[3, 3]], [[1, 2, 3, 4, 3]]] + [[ints(n, 1, 2 * n)] for n in (4, 6, 9, 20, 80)] + [[list(range(15000, 0, -1))]], ["0 <= len(ages) <= 15000"], "O(n)", "O(n)")

E("biggest-billboard", "Biggest Billboard", "stack", "monotonic-stack", "hard", "largest-rectangle-in-histogram",
  "Houses stand wall to wall, each one metre wide, and `houses[i]` is the height of house i. A rectangular billboard is painted on the front. It stands on the ground and must not reach above any house behind it. Return the largest possible area, or 0 if there are no houses.",
  '''
def biggest_billboard(houses):
    best = 0
    rising = []
    for i, height in enumerate(houses + [0]):
        start = i
        while rising and rising[-1][1] >= height:
            # This house ends here: no board of its height goes further.
            start, tall = rising.pop()
            best = max(best, tall * (i - start))
        # A lower board may reach back over the taller houses.
        rising.append((start, height))
    return best''', '''
def biggest_billboard(houses):
    best = 0
    for i in range(len(houses)):
        low = houses[i]
        for j in range(i, len(houses)):
            low = min(low, houses[j])
            best = max(best, low * (j - i + 1))
    return best''',
  [(("enumerate(houses + [0])", "enumerate(houses)"), "missed_empty"), (("rising.append((start, height))", "rising.append((i, height))"), "wrong_start")],
  ["How far can a board as high as one given house reach?", "It ends at the first lower house on each side.", "Keep a stack of heights that rise. When a lower house comes, close all taller boards: their width runs from where they began to here. The lower one inherits the earliest start of those it replaced. A height of 0 at the end closes the rest."],
  [[[3, 1, 4, 6, 5, 2]], [[2, 4]]], ["Height 4 across three houses.", "2 by 2, or 4 by 1."], lambda: [[[]], [[3]], [[0, 0]], [[2, 2, 2]], [[1, 2, 3, 4]], [[4, 3, 2, 1]]] + [[ints(n, 0, 12)] for n in (6, 10, 25, 90)] + [[list(range(1, 15000))]], ["0 <= len(houses) <= 15000"], "O(n)", "O(n)")

E("till-receipt", "Till Receipt", "stack", "matching-stack", "hard", "basic-calculator",
  "A till prints sums as text, for example `8-(2+(5-1))`. The text holds whole numbers, `+`, `-`, brackets and spaces. A minus can also stand in front of a number or a bracket, as in `-(2+3)`. Work out the value without `eval`. The text is always a correct sum.",
  '''
def till_receipt(text):
    total, sign, number = 0, 1, 0
    outside = []
    for c in text:
        if c.isdigit():
            number = number * 10 + int(c)
        elif c in "+-":
            total += sign * number
            number = 0
            sign = 1 if c == "+" else -1
        elif c == "(":
            # Remember the sum so far and the sign before the bracket.
            outside.append((total, sign))
            total, sign = 0, 1
        elif c == ")":
            total += sign * number
            number = 0
            before, sign_before = outside.pop()
            total = before + sign_before * total
    return total + sign * number''', '''
def till_receipt(text):
    return eval(text)''',
  [(("number = number * 10 + int(c)", "number = int(c)"), "misread"), (("total = before + sign_before * total", "total = before + total"), "misread")],
  ["What must you remember when a bracket opens?", "The work outside pauses until the bracket closes. Put it on a stack.", "Keep a running total, the last sign and the number being read. At an opening bracket, push the total and the sign and start afresh. At a closing one, finish the inner total, multiply it by the saved sign and add the saved total."],
  [['8-(2+(5-1))'], ["2 - (3 - 10)"]], ["", ""], lambda: [["7"], ["-5"], ["12+30"], ["-(2+3)"], ["(((9)))"], ["10-(2-(3-4))"], ["1-(     5)"], ["0"], ["1-2-3"], ["-(-(4))"], ["+".join(["(12-3)"] * 1500)]], ["1 <= len(text) <= 20000"], "O(n)", "O(n)")

E("shopping-sum", "Shopping Sum", "stack", "matching-stack", "medium", "basic-calculator-ii",
  "Work out a sum given as `text`, for example `7-2*3`. It holds whole numbers without a sign, `+`, `-`, `*`, `/` and spaces, but no brackets. Multiplying and dividing come first. Division drops everything after the point, toward zero, so 7/2 is 3. Do not use `eval`.",
  '''
def shopping_sum(text):
    parts = []
    number, sign = 0, "+"
    for c in text + "+":
        if c.isdigit():
            number = number * 10 + int(c)
        elif c != " ":
            # The sign before the number says what to do with it.
            if sign == "+":
                parts.append(number)
            elif sign == "-":
                parts.append(-number)
            elif sign == "*":
                parts.append(parts.pop() * number)
            else:
                parts.append(int(parts.pop() / number))
            number, sign = 0, c
    return sum(parts)''', '''
def shopping_sum(text):
    total = 0
    for sign, term in re.findall(r"([+-]?)([^+-]+)", text.replace(" ", "")):
        bits = re.split(r"([*/])", term)
        value = int(bits[0])
        for op, n in zip(bits[1::2], bits[2::2]):
            value = value * int(n) if op == "*" else value // int(n)
        total += -value if sign == "-" else value
    return total''',
  [(("int(parts.pop() / number)", "parts.pop() // number"), "misread"), (('for c in text + "+":', "for c in text:"), "off_by_one")],
  ["In 3+2*2, when can you be sure that the 3 is added as it is?", "Keep finished terms on a stack, and change only the last one.", "When a number is complete, look at the sign before it. Plus and minus push the number with its sign. Times and divide work on the top of the stack. Add everything at the end."],
  [['4+3*5'], [" 9/2 - 1 "]], ["", "9/2 is 4."], lambda: [["5"], ["0-7/2"], ["14-3/2"], ["2*3*4"], ["100/7/3"], ["1-1+1"], ["42"], ["6-5*2/3"], ["1+2*3-4*5+60/7"], ["10000-9999"], ["+".join(["3*4-10/3"] * 1500)]], ["1 <= len(text) <= 20000", "Nothing is divided by 0"], "O(n)", "O(n)")

E("take-off-the-coat", "Take Off the Coat", "stack", "matching-stack", "easy", "remove-outermost-parentheses",
  "Matryoshka dolls are written as brackets: `(()())` is a doll that holds two small ones. `text` lists several complete dolls next to each other. Remove the outer shell of each one, that is its first and its last bracket, and return what is left.",
  '''
def take_off_the_coat(text):
    depth = 0
    inside = []
    for bracket in text:
        if bracket == ")":
            depth -= 1
        # At depth 0 the bracket belongs to an outer shell.
        if depth > 0:
            inside.append(bracket)
        if bracket == "(":
            depth += 1
    return "".join(inside)''', '''
def take_off_the_coat(text):
    out, start, depth = "", 0, 0
    for i, c in enumerate(text):
        depth += 1 if c == "(" else -1
        if depth == 0:
            out += text[start + 1:i]
            start = i + 1
    return out''',
  [('''
def take_off_the_coat(text):
    return text[1:-1]''', "misread")],
  ["How do you notice that one doll is complete?", "Count how many brackets are open.", "Keep the depth. A bracket that opens at depth 0 or closes back to depth 0 is an outer shell and is dropped. Keep all others."],
  [['(())(()())'], ["()()"]], ["() is left from the first doll and ()() from the second.", "Both dolls are empty."], lambda: [[""], ["()"], ["(())"], ["((()))()"]] + [["".join("(" + brackets(r(0, 4)) + ")" for _ in range(n))] for n in (2, 3, 5, 9, 20)] + [["(" + brackets(8000) + ")()"]], ["0 <= len(text) <= 20000"], "O(n)", "O(n)")

E("fix-the-fence", "Fix the Fence", "stack", "matching-stack", "easy", "minimum-add-to-make-parentheses-valid",
  "A fence is drawn as text with `(` and `)`. It is complete when every `(` has a later `)` as its partner and the other way round. You may add single brackets anywhere. Return the smallest number you must add to complete the fence.",
  '''
def fix_the_fence(fence):
    unclosed = added = 0
    for post in fence:
        if post == "(":
            unclosed += 1
        elif unclosed:
            unclosed -= 1
        else:
            # A closing post without a partner needs one before it.
            added += 1
    return added + unclosed''', '''
def fix_the_fence(fence):
    while "()" in fence:
        fence = fence.replace("()", "")
    return len(fence)''',
  [('''
def fix_the_fence(fence):
    return abs(fence.count("(") - fence.count(")"))''', "misread"), (("return added + unclosed", "return added"), "missed_empty")],
  ["What is missing in \")(\"?", "Match brackets from left to right and count what stays alone.", "Count open brackets. A closing one uses up an open one if there is any, otherwise you must add a partner. At the end every bracket that is still open needs one too."],
  [[')()('], [")("]], ["", "Both are alone, although there is one of each."], lambda: [[""], ["("], ["()"], ["((("], [")))"]] + [[word(n, "()")] for n in (4, 7, 12, 40, 200)] + [["(" * 8000 + ")" * 9000]], ["0 <= len(fence) <= 20000"], "O(n)", "O(1)")

E("longest-good-fence", "Longest Good Fence", "stack", "matching-stack", "hard", "longest-valid-parentheses",
  "A fence is drawn with `(` and `)`. A piece is good if every bracket in it has its partner inside the same piece, in the right order. Return the length of the longest good piece of neighbouring brackets, or 0 if there is none.",
  '''
def longest_good_fence(fence):
    best = 0
    # The bottom entry is the last place that can not be part of a good piece.
    places = [-1]
    for i, post in enumerate(fence):
        if post == "(":
            places.append(i)
        else:
            places.pop()
            if places:
                best = max(best, i - places[-1])
            else:
                places.append(i)
    return best''', '''
def longest_good_fence(fence):
    best = 0
    for i in range(len(fence)):
        depth = 0
        for j in range(i, len(fence)):
            depth += 1 if fence[j] == "(" else -1
            if depth < 0:
                break
            if depth == 0:
                best = max(best, j - i + 1)
    return best''',
  [(("places = [-1]", "places = [0]"), "wrong_start"), ('''
def longest_good_fence(fence):
    opened = pairs = 0
    for post in fence:
        if post == "(":
            opened += 1
        elif opened:
            opened -= 1
            pairs += 1
    return 2 * pairs''', "misread")],
  ["When a bracket closes, where did the good piece that ends here begin?", "It began just after the last bracket that has no partner yet.", "Keep a stack of places without a partner, with -1 at the bottom. A closing bracket removes the top. What is then on top is the border, and the distance to it is the length. If the stack is empty, this bracket becomes the new border."],
  [["(()"], ['())(())']], ["", "(()) at the end."], lambda: [[""], ["("], ["()"], ["()(()"], ["()(())"], ["))(("]] + [[word(n, "()")] for n in (6, 11, 30, 90)] + [["(" + brackets(8000) + ")))(((" + brackets(900)]], ["0 <= len(fence) <= 20000"], "O(n)", "O(n)")

E("plate-dispenser", "Plate Dispenser", "stack", "matching-stack", "medium", "validate-stack-sequences",
  "Clean plates are put on a pile in the order `washed`. At any time someone may take the top plate. All plates have different numbers. Return True if they can be taken in exactly the order `taken`.",
  '''
def plate_dispenser(washed, taken):
    pile = []
    next_out = 0
    for plate in washed:
        pile.append(plate)
        # Take plates as soon as they are on top and wanted next.
        while pile and pile[-1] == taken[next_out]:
            pile.pop()
            next_out += 1
    return not pile''', '''
def plate_dispenser(washed, taken):
    place = {p: i for i, p in enumerate(washed)}
    order = [place[t] for t in taken]
    # Impossible exactly when a later, then an earlier, then a middle plate is taken.
    return not any(order[j] < order[k] < order[i] for i in range(len(order)) for j in range(i + 1, len(order)) for k in range(j + 1, len(order)))''',
  [(("while pile and pile[-1] == taken[next_out]:", "if pile and pile[-1] == taken[next_out]:"), "wrong_loop")],
  ["Is there ever a reason to wait when the wanted plate is on top?", "Play it through with a real stack.", "Put the plates on the pile one by one. After each, take plates off as long as the top is the next one in the wanted order. If the pile is empty at the end, the order is possible."],
  [[[3, 1, 4, 2], [1, 4, 3, 2]], [[1, 2, 3], [3, 1, 2]]], ["", "After 3 is taken, 2 lies on 1."],
  lambda: [[[], []], [[1], [1]], [[1, 2], [1, 2]], [[1, 2], [2, 1]]] + [(lambda a: [a, random.sample(a, n)])(random.sample(range(99), n)) for n in (3, 3, 4, 4, 5)] + [[list(range(n)), [x for k in range(0, n, 3) for x in reversed(range(k, min(n, k + 3)))]] for n in (6, 20, 40, 12000)], ["0 <= len(washed) = len(taken) <= 12000"], "O(n)", "O(n)")

E("lowest-in-every-run", "Lowest in Every Run", "stack", "monotonic-stack", "medium", "sum-of-subarray-minimums",
  "For every run of neighbouring values in `levels`, take the smallest value in it. Return the sum of all these smallest values.",
  '''
def lowest_in_every_run(levels):
    total = here = 0
    rising = []
    for level in levels:
        count = 1
        # Runs that end here and had a higher minimum now get this one.
        while rising and rising[-1][0] >= level:
            value, times = rising.pop()
            here -= value * times
            count += times
        rising.append((level, count))
        here += level * count
        # here is the sum of the minimums of all runs that end at this value.
        total += here
    return total''', '''
def lowest_in_every_run(levels):
    total = 0
    for i in range(len(levels)):
        low = levels[i]
        for v in levels[i:]:
            low = min(low, v)
            total += low
    return total''',
  [(("            count += times\n", ""), "misread"), (("            here -= value * times\n", ""), "misread")],
  ["For how many runs is one given value the smallest?", "Keep the sum for all runs that end at the current place, and update it.", "Use a stack of values that rise, each with the number of runs it is the minimum of. A smaller value takes over the runs of all larger ones on top. Correct the sum of the current place and add it to the total."],
  [[[6, 2, 4]], [[5]]], ["6 2 4 + 2 2 + 2 = 18.", ""], lambda: [[[]], [[2, 2]], [[1, 2, 3]], [[3, 2, 1]], [[0, 7]]] + [[ints(n, 1, 20)] for n in (5, 8, 14, 40, 120)] + [[list(range(1, 15000))]], ["0 <= len(levels) <= 15000", "0 <= levels[i]"], "O(n)", "O(n)")

E("low-high-middle", "Low, High, Middle", "stack", "monotonic-stack", "medium", "132-pattern",
  "A tide record `sea` shows heights over time. Return True if there are three moments, in this order, where the first height is the lowest of the three, the second the highest, and the third strictly between them. They need not be next to each other.",
  '''
def low_high_middle(sea):
    waiting = []
    middle = -inf
    for height in reversed(sea):
        # middle has something higher between it and this moment.
        if height < middle:
            return True
        while waiting and waiting[-1] < height:
            middle = waiting.pop()
        waiting.append(height)
    return False''', '''
def low_high_middle(sea):
    n = len(sea)
    return any(min(sea[:j], default=inf) < sea[k] < sea[j] for j in range(n) for k in range(j + 1, n))''',
  [(("if height < middle:", "if height <= middle:"), "off_by_one"), (("while waiting and waiting[-1] < height:", "if waiting and waiting[-1] < height:"), "wrong_loop")],
  ["Which of the three is the easiest to find once the other two are known?", "Walk from the right and keep the best candidate for the third value.", "From right to left, keep a stack. A new height takes all smaller ones off the stack, and the last one taken is the largest possible third value for it. If a later height is below that third value, the pattern is complete."],
  [[[6, 2, 8, 5]], [[2, 4, 5, 9]]], ["2, 8, 5.", ""], lambda: [[[]], [[1, 3]], [[1, 3, 2]], [[1, 2, 1]], [[-1, 3, 2, 0]], [[1, 0, 1, -4, -3]], [[3, 5, 0, 3, 4]], [[2, 2, 2]], [[5, 5, 6, 5]]] + [[ints(n, 0, 2 * n)] for n in (4, 5, 6, 8)] + [[list(range(15000))]], ["0 <= len(sea) <= 15000"], "O(n)", "O(n)")

E("slow-trucks", "Slow Trucks", "stack", "monotonic-stack", "medium", "car-fleet",
  "Trucks drive on a narrow road to a town `goal` kilometres away. Truck i is at `places[i]`, all different, and drives `speeds[i]` km per hour. Nobody can overtake: a faster truck that catches up drives on right behind at the slower speed. Trucks driving together form one group, also if they only meet at the goal. Return how many groups arrive.",
  '''
def slow_trucks(goal, places, speeds):
    groups = 0
    slowest = 0
    # Start with the truck nearest to the goal.
    for place, speed in sorted(zip(places, speeds), reverse=True):
        hours = (goal - place) / speed
        if hours > slowest:
            # It never catches the group in front.
            groups += 1
            slowest = hours
    return groups''', '''
def slow_trucks(goal, places, speeds):
    from fractions import Fraction
    trucks = sorted(zip(places, speeds))
    times = [Fraction(goal - p, s) for p, s in trucks]
    return sum(all(t > u for u in times[i + 1:]) for i, t in enumerate(times))''',
  [(("if hours > slowest:", "if hours >= slowest:"), "off_by_one"), (("sorted(zip(places, speeds), reverse=True)", "zip(places, speeds)"), "misread")],
  ["Which truck is never held up by anyone?", "Look at the arrival times, starting from the front.", "Work out how long each truck would need alone. Go from the truck nearest the goal backwards. If a truck needs longer than the group in front, it arrives as a new group. Otherwise it joins that group."],
  [[20, [10, 4, 16, 6], [5, 4, 2, 1]], [10, [3], [3]]], ["16 and 10 meet at the goal, 6 and 4 meet on the way.", ""],
  lambda: [[10, [], []], [100, [0, 2, 4], [4, 2, 1]], [10, [6, 8], [3, 2]], [10, [0, 4, 2], [2, 1, 3]]] + [[200, random.sample(range(0, 199), n), ints(n, 1, 9)] for n in (3, 4, 7, 15, 40, 90)] + [[10**6, random.sample(range(10**5), 15000), ints(15000, 1, 100)]], ["0 <= number of trucks <= 15000", "0 <= places[i] < goal"], "O(n log n)", "O(n)")

E("one-of-each-letter", "Neatest Name Tag", "stack", "monotonic-stack", "medium", "remove-duplicate-letters",
  "Take letters out of `text` so that every different letter stays exactly once. The others keep their order. Among all results, return the one that comes first in the dictionary. All letters are lower case.",
  '''
def neatest_name_tag(text):
    last = {letter: i for i, letter in enumerate(text)}
    tag = []
    for i, letter in enumerate(text):
        if letter in tag:
            continue
        # Drop a larger letter if it comes again later.
        while tag and tag[-1] > letter and last[tag[-1]] > i:
            tag.pop()
        tag.append(letter)
    return "".join(tag)''', '''
def neatest_name_tag(text):
    if not text:
        return ""
    for c in sorted(set(text)):
        rest = text[text.index(c):]
        if set(rest) == set(text):
            return c + neatest_name_tag(rest.replace(c, ""))''',
  [((" and last[tag[-1]] > i", ""), "misread"), (("        if letter in tag:\n            continue\n", ""), "wrong_duplicates")],
  ["You wrote c and now an a comes. When may you erase the c?", "Only if another c follows later.", "Build the tag letter by letter. Skip letters it already has. Before adding one, remove larger letters from the end as long as they appear again later. Remember the last place of every letter for that."],
  [["bcabc"], ['dbacbd']], ["", "acbd"], lambda: [[""], ["a"], ["ba"], ["aaa"], ["abacb"]] + [[word(n, "abcdef")] for n in (6, 9, 15, 40, 200)] + [[word(15000, "abcdefghijklmnopqrstuvwxyz")]], ["0 <= len(text) <= 15000"], "O(n)", "O(alphabet)")

E("next-discount", "The Next Discount", "stack", "monotonic-stack", "easy", "final-prices-with-a-special-discount-in-a-shop",
  "Items lie on a belt with their `prices`. For item i the till looks for the first later item that costs the same or less, and takes that price off. If there is none, the full price is paid. Return what is paid for each item.",
  '''
def next_discount(prices):
    paid = prices[:]
    waiting = []
    for i, price in enumerate(prices):
        while waiting and prices[waiting[-1]] >= price:
            paid[waiting.pop()] -= price
        waiting.append(i)
    return paid''', '''
def next_discount(prices):
    return [p - next((q for q in prices[i + 1:] if q <= p), 0) for i, p in enumerate(prices)]''',
  [((">= price:", "> price:"), "off_by_one"), (("while waiting", "if waiting"), "wrong_loop")],
  ["Which items still wait for a discount?", "The waiting items cost more and more from bottom to top.", "Keep a stack of items without a discount. A new item gives its price to every item on top that costs the same or more. Then it waits itself."],
  [[[9, 6, 7, 3, 5]], [[1, 2, 3]]], ["9 - 6, 6 - 3, 7 - 3, 3, 5.", "Nothing gets cheaper."], lambda: [[[]], [[5]], [[5, 5]], [[10, 1, 1, 6]]] + [[ints(n, 1, 20)] for n in (4, 7, 15, 50, 90)] + [[list(range(1, 12000)) + [1]]], ["0 <= len(prices) <= 12000", "1 <= prices[i]"], "O(n)", "O(n)")

E("gift-box-points", "Gift Box Points", "stack", "matching-stack", "medium", "score-of-parentheses",
  "Gift boxes are drawn as brackets. An empty box `()` is worth 1 point. Boxes side by side are added: `()()` is worth 2. A box around other boxes doubles their value: `(()())` is worth 4. Return the value of the whole drawing, which is always complete.",
  '''
def gift_box_points(boxes):
    # Each level holds the points collected inside the current box.
    levels = [0]
    for bracket in boxes:
        if bracket == "(":
            levels.append(0)
        else:
            inside = levels.pop()
            levels[-1] += max(1, 2 * inside)
    return levels[0]''', '''
def gift_box_points(boxes):
    total = depth = 0
    for i, c in enumerate(boxes):
        depth += 1 if c == "(" else -1
        if c == ")" and boxes[i - 1] == "(":
            total += 2 ** depth
    return total''',
  [(("max(1, 2 * inside)", "2 * inside"), "missed_empty"), (("max(1, 2 * inside)", "1 + 2 * inside"), "misread")],
  ["When a box closes, what do you need to know about its inside?", "Keep the points of each open box on a stack.", "Push 0 when a box opens. When it closes, take its points off the stack. An empty box gives 1, any other gives double. Add this to the box around it."],
  [["(()())"], ["()()"]], ["2 times (1 + 1).", ""], lambda: [["()"], ["(())"], ["((()))"], ["(()(()))"]] + [[brackets(n)] for n in (4, 6, 9, 14, 25)] + [["()" * 9000]], ["2 <= len(boxes) <= 20000"], "O(n)", "O(n)")

E("popping-row", "Popping Row", "stack", "matching-stack", "medium", "remove-all-adjacent-duplicates-in-string-ii",
  "Bubbles in a row are written as the letters of `row`. As soon as `k` equal bubbles stand next to each other, they pop and the row closes up. This can make more bubbles pop. Return the row when nothing pops any more.",
  '''
def popping_row(row, k):
    groups = []
    for bubble in row:
        if groups and groups[-1][0] == bubble:
            groups[-1][1] += 1
        else:
            groups.append([bubble, 1])
        # When a group pops, its neighbours meet on the stack by themselves.
        if groups[-1][1] == k:
            groups.pop()
    return "".join(bubble * count for bubble, count in groups)''', '''
def popping_row(row, k):
    again = True
    while again:
        again = False
        for i in range(len(row) - k + 1):
            if row[i:i + k] == row[i] * k:
                row, again = row[:i] + row[i + k:], True
                break
    return row''',
  [('''
def popping_row(row, k):
    for c in sorted(set(row)):
        row = row.replace(c * k, "")
    return row''', "misread"), (("== k:", "> k:"), "off_by_one")],
  ["After 'aabbba' loses its b's, what stands together?", "A stack of groups remembers how many equal bubbles are at the end.", "Store each letter with its count on a stack. Add a bubble to the top group or start a new one. When the count reaches k, remove the group. The next bubble then meets the group before it."],
  [["aabbba", 3], ["abcd", 2]], ["bbb pops, then aaa.", ""], lambda: [["", 2], ["aa", 2], ["aaa", 2], ["abba", 2], ["deeedbbcccbdaa", 3], ["pbbcggttciiippooaais", 2]] + [[word(n, "ab"), k] for n, k in ((8, 2), (15, 3), (40, 3), (90, 4))] + [[("ab" * 4500 + "ba" * 4500), 2]], ["0 <= len(row) <= 18000", "2 <= k"], "O(n)", "O(n)")

E("largest-lit-window", "Largest Lit Window", "stack", "monotonic-stack", "hard", "maximal-rectangle",
  "A tower at night is a grid of windows, 1 for lit and 0 for dark. Return the number of windows in the largest rectangle that is completely lit, or 0 if everything is dark.",
  '''
def largest_lit_window(tower):
    heights = [0] * len(tower[0])
    best = 0
    for row in tower:
        # heights[c] counts lit windows upward from this row.
        heights = [h + 1 if lit else 0 for h, lit in zip(heights, row)]
        rising = []
        for i, height in enumerate(heights + [0]):
            start = i
            while rising and rising[-1][1] >= height:
                start, tall = rising.pop()
                best = max(best, tall * (i - start))
            rising.append((start, height))
    return best''', '''
def largest_lit_window(tower):
    best = 0
    for top in range(len(tower)):
        full = [1] * len(tower[0])
        for bottom in range(top, len(tower)):
            full = [a & b for a, b in zip(full, tower[bottom])]
            run = 0
            for f in full:
                run = run + 1 if f else 0
                best = max(best, run * (bottom - top + 1))
    return best''',
  [(("h + 1 if lit else 0", "h + lit"), "misread"), (("enumerate(heights + [0])", "enumerate(heights)"), "missed_empty")],
  ["Look at one row as the ground. What do the lit windows above it look like?", "Each row gives a row of towers. Find the largest rectangle in it.", "For each row, count how many lit windows stand on top of each other up to there. Then solve the billboard problem for these heights with a stack. The best result of all rows is the answer."],
  [[[[0, 1, 1, 0], [1, 1, 1, 0], [1, 1, 1, 1]]], [[[0]]]], ["The two middle columns are lit in all three rows, and 2 by 3 at the bottom left is as large.", ""],
  lambda: [[[[1]]], [[[1, 1, 1]]], [[[1], [1], [0]]]] + [[[[int(random.random() < q) for _ in range(w)] for _ in range(h)]] for h, w, q in ((3, 4, .6), (4, 4, .7), (6, 5, .7), (8, 9, .8), (20, 20, .8), (150, 150, .95))] + [[[[1] * 100 for _ in range(100)]]], ["1 <= rows, columns <= 150"], "O(rows · columns)", "O(columns)")
